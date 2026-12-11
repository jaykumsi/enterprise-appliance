# Maple & Main Supply Chain: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### RETAIL_SUPPLY_CHAIN-FULL-B01: Warehouses and stores per region

*Network*

Per `Region`: warehouses and stores. Count each table separately and join the two counts.

**Reference answer**

```sql
WITH w AS (SELECT Region, COUNT(*) AS Warehouses FROM retail_supply_chain.Warehouses GROUP BY Region),
s AS (SELECT Region, COUNT(*) AS Stores FROM retail_supply_chain.Stores GROUP BY Region)
SELECT w.Region, w.Warehouses, COALESCE(s.Stores, 0) AS Stores
FROM w
LEFT JOIN s ON s.Region = w.Region
ORDER BY w.Warehouses DESC;
```

**Result on the full data:** 4 rows:

| Region | Warehouses | Stores |
|---|---|---|
| South | 18 | 18 |
| North | 12 | 12 |
| West | 12 | 12 |
| East | 8 | 8 |

### RETAIL_SUPPLY_CHAIN-FULL-B02: Staff by job title

*Staff*

Per `JobTitle`: employees and how many are Active, OnLeave and Terminated. Order by employees, most first.

**Reference answer**

```sql
SELECT JobTitle, COUNT(*) AS Employees,
       SUM(CASE WHEN EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS Active,
       SUM(CASE WHEN EmploymentStatus = 'OnLeave' THEN 1 ELSE 0 END) AS OnLeave,
       SUM(CASE WHEN EmploymentStatus = 'Terminated' THEN 1 ELSE 0 END) AS Terminated
FROM retail_supply_chain.Employees
GROUP BY JobTitle
ORDER BY Employees DESC;
```

**Result on the full data:** 6 rows; the first 5:

| JobTitle | Employees | Active | OnLeave | Terminated |
|---|---|---|---|---|
| Warehouse Manager | 50 | 50 | 0 | 0 |
| Picker | 40 | 34 | 3 | 3 |
| Forklift Operator | 33 | 31 | 1 | 1 |
| Inventory Clerk | 29 | 28 | 0 | 1 |
| Receiving Clerk | 28 | 25 | 1 | 2 |

### RETAIL_SUPPLY_CHAIN-FULL-B03: Movements by status and category

*Movements*

Count the stock movements, units and value per `Status`, category (Receipt, Dispatch, Return) and `Direction`.

**Reference answer**

```sql
SELECT Status, CASE MovementCategory WHEN 'A' THEN 'Receipt' WHEN 'B' THEN 'Dispatch' ELSE 'Return' END AS Category, Direction, COUNT(*) AS Movements,
       SUM(MovedUnits) AS Units, SUM(MovementValue) AS Value
FROM retail_supply_chain.StockMovements
GROUP BY Status, MovementCategory, Direction
ORDER BY Status, Category;
```

**Result on the full data:** 5 rows:

| Status | Category | Direction | Movements | Units | Value |
|---|---|---|---|---|---|
| Closed | Dispatch | OUT | 100 | 2245 | 30992.37 |
| Closed | Receipt | IN | 100 | 7952 | 108764.28 |
| Closed | Return | IN | 4 | 173 | 1856.29 |
| Open | Return | IN | 24 | 1558 | 24850.54 |
| Pending | Return | IN | 12 | 724 | 9316.28 |

### RETAIL_SUPPLY_CHAIN-FULL-B04: Bought and made products

*Products*

Per `Sourcing`: products, the lowest, highest and average `UnitCost` (two decimals) and the product id range.

**Reference answer**

```sql
SELECT Sourcing, COUNT(*) AS Products, MIN(UnitCost) AS MinCost, MAX(UnitCost) AS MaxCost,
       CAST(AVG(UnitCost) AS DECIMAL(8,2)) AS AvgCost, MIN(ProductID) AS FirstID, MAX(ProductID) AS LastID
FROM retail_supply_chain.Products
GROUP BY Sourcing
ORDER BY Sourcing;
```

**Result on the full data:** 2 rows:

| Sourcing | Products | MinCost | MaxCost | AvgCost | FirstID | LastID |
|---|---|---|---|---|---|---|
| Bought | 50 | 5.77 | 28.97 | 15.09 | 1 | 50 |
| Made | 50 | 6.32 | 18.38 | 12.99 | 51 | 100 |

### RETAIL_SUPPLY_CHAIN-FULL-B05: Supplier lead times

*Suppliers*

Bucket the suppliers by `LeadTimeDays`: `1 week or less`, `8-14 days`, `15+ days`. Per bucket: suppliers and the products they are approved for in `SupplierProducts`.

**Reference answer**

```sql
WITH s AS (
    SELECT s.SupplierID, s.LeadTimeDays, COUNT(sp.SupplierProductID) AS Products
    FROM retail_supply_chain.Suppliers s
    LEFT JOIN retail_supply_chain.SupplierProducts sp ON sp.SupplierID = s.SupplierID
    GROUP BY s.SupplierID, s.LeadTimeDays
)
SELECT CASE WHEN LeadTimeDays <= 7 THEN '1 week or less' WHEN LeadTimeDays <= 14 THEN '8-14 days' ELSE '15+ days' END AS LeadTime,
       COUNT(*) AS Suppliers, SUM(Products) AS ApprovedProducts
FROM s
GROUP BY CASE WHEN LeadTimeDays <= 7 THEN '1 week or less' WHEN LeadTimeDays <= 14 THEN '8-14 days' ELSE '15+ days' END
ORDER BY MIN(LeadTimeDays);
```

**Result on the full data:** 3 rows:

| LeadTime | Suppliers | ApprovedProducts |
|---|---|---|
| 1 week or less | 30 | 63 |
| 8-14 days | 13 | 25 |
| 15+ days | 7 | 15 |

### RETAIL_SUPPLY_CHAIN-FULL-B06: Most used materials

*Materials*

Per material: the recipes (`BillOfMaterials` rows) it appears in and its `UnitCost`. Return the ten used in the most recipes.

**Reference answer**

```sql
SELECT m.MaterialCode, m.MaterialName, m.UnitCost, COUNT(*) AS Recipes
FROM retail_supply_chain.BillOfMaterials b
JOIN retail_supply_chain.Materials m ON m.MaterialID = b.MaterialID
GROUP BY m.MaterialCode, m.MaterialName, m.UnitCost
ORDER BY Recipes DESC, m.MaterialCode
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| MaterialCode | MaterialName | UnitCost | Recipes |
|---|---|---|---|
| MAT-00001 | Navy Cotton Canvas - Standard | 7.40 | 4 |
| MAT-00004 | Sage Cotton Canvas - Standard | 7.40 | 4 |
| MAT-00007 | Sand Cotton Canvas - Standard | 7.40 | 4 |
| MAT-00010 | Slate Cotton Canvas - Standard | 7.40 | 4 |
| MAT-00013 | Terracotta Cotton Canvas - Standard | 7.40 | 4 |

### RETAIL_SUPPLY_CHAIN-FULL-B07: Production runs by status

*Production*

Per `ProductionStatus`: runs, planned units, planned cost and the first and last `StartDate`.

**Reference answer**

```sql
SELECT ProductionStatus, COUNT(*) AS Runs, SUM(PlannedUnits) AS Units, SUM(PlannedCost) AS PlannedCost,
       MIN(StartDate) AS FirstStart, MAX(StartDate) AS LastStart
FROM retail_supply_chain.ProductionOrders
GROUP BY ProductionStatus
ORDER BY FirstStart;
```

**Result on the full data:** 3 rows:

| ProductionStatus | Runs | Units | PlannedCost | FirstStart | LastStart |
|---|---|---|---|---|---|
| Completed | 96 | 10380 | 96767.16 | 2024-03-08 | 2024-09-25 |
| InProgress | 14 | 1560 | 10997.82 | 2024-09-29 | 2024-11-10 |
| Planned | 10 | 1400 | 10181.36 | 2024-11-15 | 2024-12-13 |

### RETAIL_SUPPLY_CHAIN-FULL-B08: Purchase orders by status

*Purchasing*

Per `PoStatus`: purchase orders, lines, units ordered and units received. Count the lines per order first.

**Reference answer**

```sql
WITH l AS (
    SELECT PurchaseOrderID, COUNT(*) AS Lines, SUM(OrderedUnits) AS Ordered, SUM(ReceivedUnits) AS Received
    FROM retail_supply_chain.PurchaseOrderLines GROUP BY PurchaseOrderID
)
SELECT po.PoStatus, COUNT(*) AS POs, SUM(l.Lines) AS Lines, SUM(l.Ordered) AS Ordered, SUM(l.Received) AS Received
FROM retail_supply_chain.PurchaseOrders po
JOIN l ON l.PurchaseOrderID = po.PurchaseOrderID
GROUP BY po.PoStatus
ORDER BY POs DESC;
```

**Result on the full data:** 2 rows:

| PoStatus | POs | Lines | Ordered | Received |
|---|---|---|---|---|
| Received | 50 | 50 | 2972 | 2972 |
| Confirmed | 25 | 56 | 3768 | 0 |

### RETAIL_SUPPLY_CHAIN-FULL-B09: Goods-in inspections

*Quality*

Per `InspectionResult`: inspections, units sampled, defects found and the defect rate in percent (two decimals).

**Reference answer**

```sql
SELECT InspectionResult, COUNT(*) AS Inspections, SUM(SampleSize) AS Sampled, SUM(DefectsFound) AS Defects,
       CAST(100.0 * SUM(DefectsFound) / SUM(SampleSize) AS DECIMAL(5,2)) AS DefectPct
FROM retail_supply_chain.QualityInspections
GROUP BY InspectionResult
ORDER BY Inspections DESC;
```

**Result on the full data:** 2 rows:

| InspectionResult | Inspections | Sampled | Defects | DefectPct |
|---|---|---|---|---|
| AcceptedWithDefects | 26 | 520 | 58 | 11.15 |
| Accepted | 24 | 480 | 0 | 0 |

### RETAIL_SUPPLY_CHAIN-FULL-B10: Movements per month

*Movements*

Per month of `MovementDate` (its first day): movements, units and value, with the category of the month (each month has one).

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1) AS Month,
       MIN(CASE MovementCategory WHEN 'A' THEN 'Receipt' WHEN 'B' THEN 'Dispatch' ELSE 'Return' END) AS Category, COUNT(*) AS Movements, SUM(MovedUnits) AS Units,
       SUM(MovementValue) AS Value
FROM retail_supply_chain.StockMovements
GROUP BY DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1)
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Category | Movements | Units | Value |
|---|---|---|---|---|
| 2024-01-01 | Receipt | 21 | 1240 | 17500.08 |
| 2024-02-01 | Receipt | 19 | 1047 | 15818.25 |
| 2024-03-01 | Receipt | 20 | 1585 | 18273.35 |
| 2024-04-01 | Receipt | 20 | 2160 | 25475.40 |
| 2024-05-01 | Receipt | 20 | 1920 | 31697.20 |

**Teaching note:** January to May are receipts, June to October dispatches, November and December returns: a training calendar, not a real one.

### RETAIL_SUPPLY_CHAIN-FULL-B11: How many suppliers per product

*Suppliers*

From `SupplierProducts`: count the approved suppliers per Bought product, then the products per number of suppliers.

**Reference answer**

```sql
WITH p AS (SELECT ProductID, COUNT(*) AS Suppliers FROM retail_supply_chain.SupplierProducts GROUP BY ProductID)
SELECT Suppliers, COUNT(*) AS Products
FROM p
GROUP BY Suppliers
ORDER BY Suppliers;
```

**Result on the full data:** 5 rows:

| Suppliers | Products |
|---|---|
| 1 | 17 |
| 2 | 19 |
| 3 | 10 |
| 4 | 3 |
| 6 | 1 |

### RETAIL_SUPPLY_CHAIN-FULL-B12: Stock below reorder level

*Stock*

Per warehouse region: balances, those below their `ReorderLevel` and the units on hand.

**Reference answer**

```sql
SELECT w.Region, COUNT(*) AS Balances,
       SUM(CASE WHEN b.QuantityOnHand < b.ReorderLevel THEN 1 ELSE 0 END) AS BelowReorder,
       SUM(b.QuantityOnHand) AS OnHand
FROM retail_supply_chain.StockBalances b
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = b.WarehouseID
GROUP BY w.Region
ORDER BY BelowReorder DESC;
```

**Result on the full data:** 4 rows:

| Region | Balances | BelowReorder | OnHand |
|---|---|---|---|
| South | 36 | 18 | 6223 |
| North | 24 | 9 | 4068 |
| West | 24 | 9 | 4380 |
| East | 16 | 4 | 2707 |

### RETAIL_SUPPLY_CHAIN-FULL-B13: Cycle count results

*Counts*

Summarize `CycleCounts`: counts, counts that differ from the system, units over, units short and the net variance (counted − system).

**Reference answer**

```sql
SELECT COUNT(*) AS Counts,
       SUM(CASE WHEN CountedQuantity <> SystemQuantity THEN 1 ELSE 0 END) AS Differences,
       SUM(CASE WHEN CountedQuantity > SystemQuantity THEN CountedQuantity - SystemQuantity ELSE 0 END) AS UnitsOver,
       SUM(CASE WHEN CountedQuantity < SystemQuantity THEN SystemQuantity - CountedQuantity ELSE 0 END) AS UnitsShort,
       SUM(CountedQuantity - SystemQuantity) AS NetVariance
FROM retail_supply_chain.CycleCounts;
```

**Result on the full data:** 1 row:

| Counts | Differences | UnitsOver | UnitsShort | NetVariance |
|---|---|---|---|---|
| 60 | 18 | 8 | 26 | -18 |

### RETAIL_SUPPLY_CHAIN-FULL-B14: Workflow transitions

*Status history*

Count the rows of `StockMovementStatusHistory` per transition (`(new)` when the from-status is NULL), with the first and last `ChangedAt`.

**Reference answer**

```sql
SELECT CONCAT(COALESCE(FromStatus, '(new)'), ' -> ', ToStatus) AS Transition, COUNT(*) AS Changes,
       MIN(ChangedAt) AS First, MAX(ChangedAt) AS Last
FROM retail_supply_chain.StockMovementStatusHistory
GROUP BY COALESCE(FromStatus, '(new)'), ToStatus
ORDER BY Changes DESC;
```

**Result on the full data:** 3 rows:

| Transition | Changes | First | Last |
|---|---|---|---|
| (new) -> Pending | 240 | 2024-01-01 09:23:30 | 2024-12-31 11:54:25 |
| Pending -> Open | 228 | 2024-01-01 12:45:30 | 2024-12-12 20:11:46 |
| Open -> Closed | 204 | 2024-01-02 02:03:30 | 2024-11-07 20:13:41 |

### RETAIL_SUPPLY_CHAIN-FULL-B15: Stores never supplied

*Stores*

List the stores that never received a dispatch (`DispatchDestinations`), with city and region.

**Reference answer**

```sql
SELECT s.StoreCode, s.StoreName, s.City, s.Region
FROM retail_supply_chain.Stores s
WHERE NOT EXISTS (SELECT 1 FROM retail_supply_chain.DispatchDestinations d WHERE d.StoreID = s.StoreID)
ORDER BY s.StoreCode;
```

**Result on the full data:** 6 rows; the first 5:

| StoreCode | StoreName | City | Region |
|---|---|---|---|
| ST-003 | Maple & Main Seattle #1 | Seattle | West |
| ST-007 | Maple & Main Phoenix #1 | Phoenix | West |
| ST-008 | Maple & Main Portland #1 | Portland | West |
| ST-016 | Maple & Main Raleigh #1 | Raleigh | South |
| ST-030 | Maple & Main Atlanta #2 | Atlanta | South |

## Intermediate

### RETAIL_SUPPLY_CHAIN-FULL-I01: Do the balances reconcile?

*Reconciliation*

Sum the Closed movements per warehouse and product (+ for IN, − for OUT) and check `OpeningQuantity` + net = `QuantityOnHand`. Per region: balances, opening, net movement, on hand and mismatches.

**Reference answer**

```sql
WITH m AS (
    SELECT WarehouseID, ProductID, SUM(CASE WHEN Direction = 'IN' THEN MovedUnits ELSE -MovedUnits END) AS Net
    FROM retail_supply_chain.StockMovements
    WHERE Status = 'Closed'
    GROUP BY WarehouseID, ProductID
)
SELECT w.Region, COUNT(*) AS Balances, SUM(b.OpeningQuantity) AS Opening, SUM(COALESCE(m.Net, 0)) AS Net,
       SUM(b.QuantityOnHand) AS OnHand,
       SUM(CASE WHEN b.OpeningQuantity + COALESCE(m.Net, 0) <> b.QuantityOnHand THEN 1 ELSE 0 END) AS Mismatches
FROM retail_supply_chain.StockBalances b
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = b.WarehouseID
LEFT JOIN m ON m.WarehouseID = b.WarehouseID AND m.ProductID = b.ProductID
GROUP BY w.Region
ORDER BY OnHand DESC;
```

**Result on the full data:** 4 rows:

| Region | Balances | Opening | Net | OnHand | Mismatches |
|---|---|---|---|---|---|
| South | 36 | 4002 | 2221 | 6223 | 0 |
| West | 24 | 2897 | 1483 | 4380 | 0 |
| North | 24 | 2706 | 1362 | 4068 | 0 |
| East | 16 | 1893 | 814 | 2707 | 0 |

### RETAIL_SUPPLY_CHAIN-FULL-I02: Movement values at standard cost

*Reconciliation*

Check that every `MovementValue` equals `MovedUnits` × the product's `UnitCost`. Per category and sourcing: movements, value and mismatches.

**Reference answer**

```sql
SELECT CASE m.MovementCategory WHEN 'A' THEN 'Receipt' WHEN 'B' THEN 'Dispatch' ELSE 'Return' END AS Category, p.Sourcing, COUNT(*) AS Movements, SUM(m.MovementValue) AS Value,
       SUM(CASE WHEN m.MovementValue <> m.MovedUnits * p.UnitCost THEN 1 ELSE 0 END) AS Mismatches
FROM retail_supply_chain.StockMovements m
JOIN retail_supply_chain.Products p ON p.ProductID = m.ProductID
GROUP BY m.MovementCategory, p.Sourcing
ORDER BY Category, p.Sourcing;
```

**Result on the full data:** 5 rows:

| Category | Sourcing | Movements | Value | Mismatches |
|---|---|---|---|---|
| Dispatch | Bought | 50 | 15938.05 | 0 |
| Dispatch | Made | 50 | 15054.32 | 0 |
| Receipt | Bought | 50 | 44552.88 | 0 |
| Receipt | Made | 50 | 64211.40 | 0 |
| Return | Bought | 40 | 36023.11 | 0 |

### RETAIL_SUPPLY_CHAIN-FULL-I03: Planned cost from the recipe

*Production*

Compute each Made product's recipe cost (Σ `QuantityPerUnit` × material `UnitCost`) and check `PlannedCost` = recipe cost × `PlannedUnits` (rounded to cents). Per status: runs and mismatches, and the average ratio recipe cost / product `UnitCost` (three decimals).

**Reference answer**

```sql
WITH r AS (
    SELECT b.ProductID, SUM(b.QuantityPerUnit * m.UnitCost) AS RecipeCost
    FROM retail_supply_chain.BillOfMaterials b
    JOIN retail_supply_chain.Materials m ON m.MaterialID = b.MaterialID
    GROUP BY b.ProductID
)
SELECT po.ProductionStatus, COUNT(*) AS Runs,
       SUM(CASE WHEN ROUND(r.RecipeCost * po.PlannedUnits, 2) <> po.PlannedCost THEN 1 ELSE 0 END) AS Mismatches,
       CAST(AVG(r.RecipeCost / p.UnitCost) AS DECIMAL(6,3)) AS RecipeToStandard
FROM retail_supply_chain.ProductionOrders po
JOIN r ON r.ProductID = po.ProductID
JOIN retail_supply_chain.Products p ON p.ProductID = po.ProductID
GROUP BY po.ProductionStatus
ORDER BY Runs DESC;
```

**Result on the full data:** 3 rows:

| ProductionStatus | Runs | Mismatches | RecipeToStandard |
|---|---|---|---|
| Completed | 96 | 0 | 0.741 |
| InProgress | 14 | 0 | 0.741 |
| Planned | 10 | 0 | 0.741 |

**Teaching note:** The standard `UnitCost` of a Made product is higher than its material cost: it includes labour and overhead.

### RETAIL_SUPPLY_CHAIN-FULL-I04: Material waste

*Production*

For Completed runs, compare the material used with the recipe (`QuantityPerUnit` × `PlannedUnits`). Per material: runs, planned quantity, used quantity and waste in percent (two decimals). Return the ten materials with the most waste.

**Reference answer**

```sql
WITH u AS (SELECT ProductionOrderID, MaterialID, SUM(QuantityUsed) AS Used FROM retail_supply_chain.MaterialUsage GROUP BY ProductionOrderID, MaterialID)
SELECT m.MaterialName, COUNT(*) AS Runs, SUM(b.QuantityPerUnit * po.PlannedUnits) AS Planned, SUM(u.Used) AS Used,
       CAST(100.0 * (SUM(u.Used) - SUM(b.QuantityPerUnit * po.PlannedUnits)) / SUM(b.QuantityPerUnit * po.PlannedUnits) AS DECIMAL(6,2)) AS WastePct
FROM retail_supply_chain.ProductionOrders po
JOIN retail_supply_chain.BillOfMaterials b ON b.ProductID = po.ProductID
JOIN u ON u.ProductionOrderID = po.ProductionOrderID AND u.MaterialID = b.MaterialID
JOIN retail_supply_chain.Materials m ON m.MaterialID = b.MaterialID
WHERE po.ProductionStatus = 'Completed'
GROUP BY m.MaterialName
ORDER BY WastePct DESC, m.MaterialName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| MaterialName | Runs | Planned | Used | WastePct |
|---|---|---|---|---|
| Sand Cotton Canvas - Recycled | 6 | 529.40 | 551.68 | 4.21 |
| Slate Polyester Thread - Heavy Duty | 6 | 1680 | 1750 | 4.17 |
| Sage Lining Fabric - Standard | 7 | 294 | 304.74 | 3.65 |
| Terracotta Lining Fabric - Heavy Duty | 6 | 144 | 149.16 | 3.58 |
| Terracotta Lining Fabric - Recycled | 6 | 228 | 235.92 | 3.47 |

### RETAIL_SUPPLY_CHAIN-FULL-I05: Were the receipts on time?

*Purchasing*

Join each received PO line to its receipt movement. Per supplier lead-time bucket (`1 week or less`, `8-14 days`, `15+ days`): lines, lines received after `ExpectedDate`, and the average days late of those (one decimal).

**Reference answer**

```sql
WITH l AS (
    SELECT s.LeadTimeDays, DATEDIFF(day, po.ExpectedDate, m.MovementDate) AS DaysLate
    FROM retail_supply_chain.PurchaseOrderLines l
    JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
    JOIN retail_supply_chain.Suppliers s ON s.SupplierID = po.SupplierID
    JOIN retail_supply_chain.StockMovements m ON m.MovementID = l.ReceiptMovementID
)
SELECT CASE WHEN LeadTimeDays <= 7 THEN '1 week or less' WHEN LeadTimeDays <= 14 THEN '8-14 days' ELSE '15+ days' END AS LeadTime,
       COUNT(*) AS Lines, SUM(CASE WHEN DaysLate > 0 THEN 1 ELSE 0 END) AS Late,
       CAST(AVG(CASE WHEN DaysLate > 0 THEN 1.0 * DaysLate END) AS DECIMAL(4,1)) AS AvgDaysLate
FROM l
GROUP BY CASE WHEN LeadTimeDays <= 7 THEN '1 week or less' WHEN LeadTimeDays <= 14 THEN '8-14 days' ELSE '15+ days' END
ORDER BY MIN(LeadTimeDays);
```

**Result on the full data:** 3 rows:

| LeadTime | Lines | Late | AvgDaysLate |
|---|---|---|---|
| 1 week or less | 30 | 23 | 1.9 |
| 8-14 days | 13 | 9 | 2.3 |
| 15+ days | 7 | 6 | 2.3 |

### RETAIL_SUPPLY_CHAIN-FULL-I06: Paying above the contract price

*Purchasing*

Compare each PO line's `UnitCost` with the supplier's `ContractUnitCost` for that product. Per supplier: lines, units ordered and the amount paid above contract (units × difference). Return the ten largest.

**Reference answer**

```sql
SELECT s.SupplierName, COUNT(*) AS Lines, SUM(l.OrderedUnits) AS Units,
       SUM(l.OrderedUnits * (l.UnitCost - sp.ContractUnitCost)) AS AboveContract
FROM retail_supply_chain.PurchaseOrderLines l
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
JOIN retail_supply_chain.Suppliers s ON s.SupplierID = po.SupplierID
JOIN retail_supply_chain.SupplierProducts sp ON sp.SupplierID = po.SupplierID AND sp.ProductID = l.ProductID
GROUP BY s.SupplierName
ORDER BY AboveContract DESC, s.SupplierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SupplierName | Lines | Units | AboveContract |
|---|---|---|---|
| Silver Birch Home Goods | 5 | 335 | 145.44 |
| Birch Hollow Home Goods | 4 | 379 | 135.91 |
| Redwood Retail Supply | 4 | 407 | 129.79 |
| Summit Ridge Home Goods | 3 | 303 | 125.70 |
| Blue Heron Home Goods | 3 | 143 | 95.93 |

**Teaching note:** Every line is priced at the product's standard cost, never at the contract cost: 2,070.75 overpaid in total. A real finding for purchasing.

### RETAIL_SUPPLY_CHAIN-FULL-I07: Lines below the minimum order

*Purchasing*

List the PO lines that order fewer units than the supplier's `MinOrderUnits`: PO number, status, supplier, SKU, ordered and minimum.

**Reference answer**

```sql
SELECT po.PoNumber, po.PoStatus, s.SupplierName, p.SKU, l.OrderedUnits, sp.MinOrderUnits
FROM retail_supply_chain.PurchaseOrderLines l
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
JOIN retail_supply_chain.Suppliers s ON s.SupplierID = po.SupplierID
JOIN retail_supply_chain.Products p ON p.ProductID = l.ProductID
JOIN retail_supply_chain.SupplierProducts sp ON sp.SupplierID = po.SupplierID AND sp.ProductID = l.ProductID
WHERE l.OrderedUnits < sp.MinOrderUnits
ORDER BY po.PoNumber, p.SKU;
```

**Result on the full data:** 6 rows; the first 5:

| PoNumber | PoStatus | SupplierName | SKU | OrderedUnits | MinOrderUnits |
|---|---|---|---|---|---|
| PO-24-00002 | Received | Northstar Home Goods | HOME-00002 | 40 | 48 |
| PO-24-00011 | Received | Silver Birch Home Goods | HOME-00011 | 35 | 48 |
| PO-24-00056 | Confirmed | Granite Peak Home Goods | HOME-00045 | 24 | 48 |
| PO-24-00063 | Confirmed | Pine Valley Home Goods | HOME-00035 | 24 | 48 |
| PO-24-00067 | Confirmed | Northstar Home Goods | HOME-00037 | 24 | 48 |

### RETAIL_SUPPLY_CHAIN-FULL-I08: Dispatches by store region

*Dispatch*

Per store region: dispatches, units, value, stores reached and the warehouses that shipped.

**Reference answer**

```sql
SELECT s.Region, COUNT(*) AS Dispatches, SUM(m.MovedUnits) AS Units, SUM(m.MovementValue) AS Value,
       COUNT(DISTINCT d.StoreID) AS Stores, COUNT(DISTINCT m.WarehouseID) AS Warehouses
FROM retail_supply_chain.DispatchDestinations d
JOIN retail_supply_chain.StockMovements m ON m.MovementID = d.MovementID
JOIN retail_supply_chain.Stores s ON s.StoreID = d.StoreID
GROUP BY s.Region
ORDER BY Value DESC;
```

**Result on the full data:** 4 rows:

| Region | Dispatches | Units | Value | Stores | Warehouses |
|---|---|---|---|---|---|
| South | 36 | 788 | 11079.51 | 16 | 18 |
| North | 24 | 453 | 7172.86 | 12 | 12 |
| West | 24 | 584 | 7089.28 | 9 | 12 |
| East | 16 | 420 | 5650.72 | 7 | 8 |

### RETAIL_SUPPLY_CHAIN-FULL-I09: How long production runs take

*Production*

For Completed runs: per producing warehouse region, runs, the average days from `StartDate` to `CompletedDate` (one decimal), the shortest and the longest.

**Reference answer**

```sql
SELECT w.Region, COUNT(*) AS Runs, CAST(AVG(1.0 * DATEDIFF(day, po.StartDate, po.CompletedDate)) AS DECIMAL(4,1)) AS AvgDays,
       MIN(DATEDIFF(day, po.StartDate, po.CompletedDate)) AS Shortest, MAX(DATEDIFF(day, po.StartDate, po.CompletedDate)) AS Longest
FROM retail_supply_chain.ProductionOrders po
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = po.WarehouseID
WHERE po.ProductionStatus = 'Completed'
GROUP BY w.Region
ORDER BY AvgDays;
```

**Result on the full data:** 4 rows:

| Region | Runs | AvgDays | Shortest | Longest |
|---|---|---|---|---|
| North | 24 | 6.3 | 3 | 11 |
| South | 36 | 6.8 | 3 | 10 |
| West | 23 | 7.6 | 4 | 11 |
| East | 13 | 7.8 | 3 | 11 |

### RETAIL_SUPPLY_CHAIN-FULL-I10: Defects per supplier

*Quality*

Per supplier with inspections: inspections, units sampled, defects and the defect rate in percent (two decimals). Return the ten worst.

**Reference answer**

```sql
SELECT s.SupplierName, COUNT(*) AS Inspections, SUM(q.SampleSize) AS Sampled, SUM(q.DefectsFound) AS Defects,
       CAST(100.0 * SUM(q.DefectsFound) / SUM(q.SampleSize) AS DECIMAL(5,2)) AS DefectPct
FROM retail_supply_chain.QualityInspections q
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = q.PurchaseOrderID
JOIN retail_supply_chain.Suppliers s ON s.SupplierID = po.SupplierID
GROUP BY s.SupplierName
ORDER BY DefectPct DESC, s.SupplierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SupplierName | Inspections | Sampled | Defects | DefectPct |
|---|---|---|---|---|
| Blue Heron Home Goods | 1 | 20 | 5 | 25 |
| Clearwater Retail Supply | 1 | 20 | 5 | 25 |
| Stonebridge Retail Supply | 1 | 20 | 5 | 25 |
| Summit Ridge Retail Supply | 1 | 20 | 5 | 25 |
| Willow Brook Retail Supply | 1 | 20 | 5 | 25 |

### RETAIL_SUPPLY_CHAIN-FULL-I11: Warehouse teams

*Staff*

Join `Employees` to itself: per Warehouse Manager, the warehouse, direct reports and the Active ones. Return the ten largest teams.

**Reference answer**

```sql
SELECT w.WarehouseName, CONCAT(m.FirstName, ' ', m.LastName) AS Manager, COUNT(e.EmployeeID) AS Reports,
       SUM(CASE WHEN e.EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS ActiveReports
FROM retail_supply_chain.Employees m
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = m.WarehouseID
LEFT JOIN retail_supply_chain.Employees e ON e.ManagerEmployeeID = m.EmployeeID
WHERE m.ManagerEmployeeID IS NULL
GROUP BY w.WarehouseName, m.FirstName, m.LastName
ORDER BY Reports DESC, w.WarehouseName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| WarehouseName | Manager | Reports | ActiveReports |
|---|---|---|---|
| Atlanta Store Replenishment Depot | Avery Martinez | 4 | 4 |
| Austin Store Replenishment Depot | Ethan Turner | 4 | 4 |
| Baltimore Store Replenishment Depot | Evelyn Bennett | 4 | 3 |
| Boston Store Replenishment Depot | Noah Wilson | 4 | 4 |
| Charlotte Fulfillment Center | Scarlett Garcia | 4 | 3 |

### RETAIL_SUPPLY_CHAIN-FULL-I12: Hours in each status

*Status history*

Pivot the status history to one row per movement. Per category, for Closed movements: movements, average hours Pending → Open and Open → Closed (one decimal).

**Reference answer**

```sql
WITH h AS (
    SELECT MovementID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM retail_supply_chain.StockMovementStatusHistory
    GROUP BY MovementID
)
SELECT CASE m.MovementCategory WHEN 'A' THEN 'Receipt' WHEN 'B' THEN 'Dispatch' ELSE 'Return' END AS Category, COUNT(*) AS Movements,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS PendingHours,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS OpenHours
FROM h
JOIN retail_supply_chain.StockMovements m ON m.MovementID = h.MovementID
WHERE h.ClosedAt IS NOT NULL
GROUP BY m.MovementCategory
ORDER BY Category;
```

**Result on the full data:** 3 rows:

| Category | Movements | PendingHours | OpenHours |
|---|---|---|---|
| Dispatch | 100 | 19.6 | 18.4 |
| Receipt | 100 | 16 | 19.6 |
| Return | 4 | 19 | 11.2 |

### RETAIL_SUPPLY_CHAIN-FULL-I13: Returns not yet booked

*Returns*

Returns (category C) only change stock when Closed. Per status: returns, units and value, and the warehouses waiting for them.

**Reference answer**

```sql
SELECT Status, COUNT(*) AS Returns, SUM(MovedUnits) AS Units, SUM(MovementValue) AS Value,
       COUNT(DISTINCT WarehouseID) AS Warehouses
FROM retail_supply_chain.StockMovements
WHERE MovementCategory = 'C'
GROUP BY Status
ORDER BY Returns DESC;
```

**Result on the full data:** 3 rows:

| Status | Returns | Units | Value | Warehouses |
|---|---|---|---|---|
| Open | 24 | 1558 | 24850.54 | 24 |
| Pending | 12 | 724 | 9316.28 | 12 |
| Closed | 4 | 173 | 1856.29 | 4 |

### RETAIL_SUPPLY_CHAIN-FULL-I14: Count accuracy by who counted

*Counts*

Per job title of the counter: counts, counts with a difference, the accuracy in percent (one decimal) and the net variance.

**Reference answer**

```sql
SELECT e.JobTitle, COUNT(*) AS Counts,
       SUM(CASE WHEN c.CountedQuantity <> c.SystemQuantity THEN 1 ELSE 0 END) AS Differences,
       CAST(100.0 * SUM(CASE WHEN c.CountedQuantity = c.SystemQuantity THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS AccuracyPct,
       SUM(c.CountedQuantity - c.SystemQuantity) AS NetVariance
FROM retail_supply_chain.CycleCounts c
JOIN retail_supply_chain.Employees e ON e.EmployeeID = c.CountedByEmployeeID
GROUP BY e.JobTitle
ORDER BY AccuracyPct;
```

**Result on the full data:** 6 rows; the first 5:

| JobTitle | Counts | Differences | AccuracyPct | NetVariance |
|---|---|---|---|---|
| Forklift Operator | 9 | 4 | 55.6 | -7 |
| Picker | 15 | 6 | 60 | -3 |
| Warehouse Manager | 13 | 4 | 69.2 | -5 |
| Shift Supervisor | 4 | 1 | 75 | -1 |
| Receiving Clerk | 10 | 2 | 80 | 0 |

### RETAIL_SUPPLY_CHAIN-FULL-I15: Who inspects the goods

*Quality*

Per job title of the inspector: inspections, defects found and the defect rate in percent (two decimals), and the inspections done by someone not working at the receiving warehouse.

**Reference answer**

```sql
SELECT e.JobTitle, COUNT(*) AS Inspections, SUM(q.DefectsFound) AS Defects,
       CAST(100.0 * SUM(q.DefectsFound) / SUM(q.SampleSize) AS DECIMAL(5,2)) AS DefectPct,
       SUM(CASE WHEN e.WarehouseID <> po.WarehouseID THEN 1 ELSE 0 END) AS OtherWarehouse
FROM retail_supply_chain.QualityInspections q
JOIN retail_supply_chain.Employees e ON e.EmployeeID = q.InspectorEmployeeID
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = q.PurchaseOrderID
GROUP BY e.JobTitle
ORDER BY Inspections DESC;
```

**Result on the full data:** 6 rows; the first 5:

| JobTitle | Inspections | Defects | DefectPct | OtherWarehouse |
|---|---|---|---|---|
| Warehouse Manager | 20 | 26 | 6.50 | 0 |
| Picker | 9 | 11 | 6.11 | 0 |
| Inventory Clerk | 8 | 8 | 5 | 0 |
| Forklift Operator | 5 | 8 | 8 | 0 |
| Shift Supervisor | 4 | 3 | 3.75 | 0 |

**Teaching note:** Pickers and forklift operators sign goods-in inspections too: no quality role exists in the data.

## Advanced

### RETAIL_SUPPLY_CHAIN-FULL-A01: Completed runs with no stock receipt

*Audit*

Every Completed production run should have a receipt movement into its warehouse. Per completion month: Completed runs, runs with a receipt, runs without, and the planned units and cost of those without.

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(po.CompletedDate), MONTH(po.CompletedDate), 1) AS Month, COUNT(*) AS Completed,
       SUM(CASE WHEN m.MovementID IS NOT NULL THEN 1 ELSE 0 END) AS Received,
       SUM(CASE WHEN m.MovementID IS NULL THEN 1 ELSE 0 END) AS NotReceived,
       SUM(CASE WHEN m.MovementID IS NULL THEN po.PlannedUnits ELSE 0 END) AS UnitsMissing,
       SUM(CASE WHEN m.MovementID IS NULL THEN po.PlannedCost ELSE 0 END) AS CostMissing
FROM retail_supply_chain.ProductionOrders po
LEFT JOIN retail_supply_chain.StockMovements m ON m.ProductionOrderID = po.ProductionOrderID
WHERE po.ProductionStatus = 'Completed'
GROUP BY DATEFROMPARTS(YEAR(po.CompletedDate), MONTH(po.CompletedDate), 1)
ORDER BY Month;
```

**Result on the full data:** 7 rows; the first 5:

| Month | Completed | Received | NotReceived | UnitsMissing | CostMissing |
|---|---|---|---|---|---|
| 2024-03-01 | 12 | 12 | 0 | 0 | 0 |
| 2024-04-01 | 19 | 19 | 0 | 0 | 0 |
| 2024-05-01 | 27 | 19 | 8 | 1100 | 6241.20 |
| 2024-06-01 | 9 | 0 | 9 | 1160 | 8308.87 |
| 2024-07-01 | 9 | 0 | 9 | 800 | 7397.06 |

**Teaching note:** A real finding: 46 of the 96 Completed runs never reached stock. In this training data receipts stop after May, so the later runs have nowhere to go; in a real plant this is goods lost between the line and the shelf.

### RETAIL_SUPPLY_CHAIN-FULL-A02: Buying from the cheapest approved supplier

*Purchasing*

For every PO line, rank the approved suppliers of the product by `ContractUnitCost` with `ROW_NUMBER` and find the cheapest. Per PO status: lines, lines placed with the cheapest supplier, and the extra cost of the others at contract prices (units × (their contract − cheapest contract)).

**Reference answer**

```sql
WITH c AS (
    SELECT ProductID, SupplierID, ContractUnitCost,
           ROW_NUMBER() OVER (PARTITION BY ProductID ORDER BY ContractUnitCost, SupplierID) AS Rn
    FROM retail_supply_chain.SupplierProducts
)
SELECT po.PoStatus, COUNT(*) AS Lines,
       SUM(CASE WHEN po.SupplierID = best.SupplierID THEN 1 ELSE 0 END) AS AtCheapest,
       SUM(l.OrderedUnits * (mine.ContractUnitCost - best.ContractUnitCost)) AS ExtraCost
FROM retail_supply_chain.PurchaseOrderLines l
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
JOIN c best ON best.ProductID = l.ProductID AND best.Rn = 1
JOIN retail_supply_chain.SupplierProducts mine ON mine.SupplierID = po.SupplierID AND mine.ProductID = l.ProductID
GROUP BY po.PoStatus
ORDER BY Lines DESC;
```

**Result on the full data:** 2 rows:

| PoStatus | Lines | AtCheapest | ExtraCost |
|---|---|---|---|
| Confirmed | 56 | 22 | 423.12 |
| Received | 50 | 28 | 348.95 |

### RETAIL_SUPPLY_CHAIN-FULL-A03: Net stock flow by month

*Trends*

Per month: units in and out of Closed movements, the net, and the running stock change with `SUM() OVER`.

**Reference answer**

```sql
WITH m AS (
    SELECT DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1) AS Month,
           SUM(CASE WHEN Direction = 'IN' THEN MovedUnits ELSE 0 END) AS UnitsIn,
           SUM(CASE WHEN Direction = 'OUT' THEN MovedUnits ELSE 0 END) AS UnitsOut
    FROM retail_supply_chain.StockMovements
    WHERE Status = 'Closed'
    GROUP BY DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1)
)
SELECT Month, UnitsIn, UnitsOut, UnitsIn - UnitsOut AS Net, SUM(UnitsIn - UnitsOut) OVER (ORDER BY Month) AS RunningChange
FROM m
ORDER BY Month;
```

**Result on the full data:** 11 rows; the first 5:

| Month | UnitsIn | UnitsOut | Net | RunningChange |
|---|---|---|---|---|
| 2024-01-01 | 1240 | 0 | 1240 | 1240 |
| 2024-02-01 | 1047 | 0 | 1047 | 2287 |
| 2024-03-01 | 1585 | 0 | 1585 | 3872 |
| 2024-04-01 | 2160 | 0 | 2160 | 6032 |
| 2024-05-01 | 1920 | 0 | 1920 | 7952 |

### RETAIL_SUPPLY_CHAIN-FULL-A04: Days between deliveries to a store

*Stores*

Use `LAG` over the dispatches of each store (through `DispatchDestinations`) for the days between consecutive deliveries. Per store region: stores with a repeat delivery, the average gap (one decimal), shortest and longest.

**Reference answer**

```sql
WITH g AS (
    SELECT d.StoreID,
           DATEDIFF(day, LAG(m.MovementDate) OVER (PARTITION BY d.StoreID ORDER BY m.MovementDate, m.MovementID), m.MovementDate) AS Gap
    FROM retail_supply_chain.DispatchDestinations d
    JOIN retail_supply_chain.StockMovements m ON m.MovementID = d.MovementID
)
SELECT s.Region, COUNT(DISTINCT g.StoreID) AS Stores, CAST(AVG(1.0 * g.Gap) AS DECIMAL(6,1)) AS AvgGap,
       MIN(g.Gap) AS Shortest, MAX(g.Gap) AS Longest
FROM g
JOIN retail_supply_chain.Stores s ON s.StoreID = g.StoreID
WHERE g.Gap IS NOT NULL
GROUP BY s.Region
ORDER BY AvgGap;
```

**Result on the full data:** 4 rows:

| Region | Stores | AvgGap | Shortest | Longest |
|---|---|---|---|---|
| West | 6 | 35.1 | 1 | 75 |
| East | 5 | 35.3 | 1 | 82 |
| South | 12 | 36.3 | 1 | 116 |
| North | 10 | 57.8 | 1 | 122 |

### RETAIL_SUPPLY_CHAIN-FULL-A05: Months of cover

*Stock*

Per product: units on hand (all warehouses), units dispatched in the five dispatch months (June to October) and the months of cover (on hand / monthly dispatch, one decimal). Return the ten products with the least cover.

**Reference answer**

```sql
WITH oh AS (SELECT ProductID, SUM(QuantityOnHand) AS OnHand FROM retail_supply_chain.StockBalances GROUP BY ProductID),
d AS (SELECT ProductID, SUM(MovedUnits) AS Dispatched FROM retail_supply_chain.StockMovements
      WHERE MovementCategory = 'B' AND Status = 'Closed' GROUP BY ProductID)
SELECT p.SKU, p.ProductName, p.Sourcing, oh.OnHand, d.Dispatched,
       CAST(oh.OnHand / (d.Dispatched / 5.0) AS DECIMAL(6,1)) AS MonthsOfCover
FROM retail_supply_chain.Products p
JOIN oh ON oh.ProductID = p.ProductID
JOIN d ON d.ProductID = p.ProductID
ORDER BY MonthsOfCover, p.SKU
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SKU | ProductName | Sourcing | OnHand | Dispatched | MonthsOfCover |
|---|---|---|---|---|---|
| PL-00025 | Laundry Bag - Terracotta | Made | 50 | 40 | 6.3 |
| PL-00049 | Storage Cube - Slate | Made | 120 | 39 | 15.4 |
| HOME-00006 | Insulated Water Bottle 750ml - Navy | Bought | 69 | 22 | 15.7 |
| HOME-00015 | Canvas Daypack 20L - Terracotta | Bought | 64 | 20 | 16 |
| HOME-00026 | LED Desk Lamp - Navy | Bought | 121 | 37 | 16.4 |

### RETAIL_SUPPLY_CHAIN-FULL-A06: Materials needed for open production

*Production*

For Planned and InProgress runs, the materials still needed: recipe quantity × planned units minus what has been used so far. Per material: runs, quantity still needed and its cost. Return the ten most expensive.

**Reference answer**

```sql
WITH u AS (SELECT ProductionOrderID, MaterialID, SUM(QuantityUsed) AS Used FROM retail_supply_chain.MaterialUsage GROUP BY ProductionOrderID, MaterialID)
SELECT m.MaterialName, COUNT(*) AS Runs,
       SUM(b.QuantityPerUnit * po.PlannedUnits - COALESCE(u.Used, 0)) AS StillNeeded,
       SUM((b.QuantityPerUnit * po.PlannedUnits - COALESCE(u.Used, 0)) * m.UnitCost) AS Cost
FROM retail_supply_chain.ProductionOrders po
JOIN retail_supply_chain.BillOfMaterials b ON b.ProductID = po.ProductID
JOIN retail_supply_chain.Materials m ON m.MaterialID = b.MaterialID
LEFT JOIN u ON u.ProductionOrderID = po.ProductionOrderID AND u.MaterialID = b.MaterialID
WHERE po.ProductionStatus IN ('Planned', 'InProgress')
GROUP BY m.MaterialName
ORDER BY Cost DESC, m.MaterialName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| MaterialName | Runs | StillNeeded | Cost |
|---|---|---|---|
| Navy Cotton Canvas - Standard | 2 | 190.56 | 1410.1440 |
| Sage Cotton Canvas - Standard | 3 | 180.51 | 1335.7740 |
| Navy Cotton Canvas - Recycled | 1 | 141.60 | 1173.8640 |
| Sand Cotton Canvas - Recycled | 1 | 141.60 | 1173.8640 |
| Slate Cotton Canvas - Recycled | 1 | 141.60 | 1173.8640 |

### RETAIL_SUPPLY_CHAIN-FULL-A07: Do late deliveries have more defects?

*Quality*

Mark each received PO as on time or late (its latest receipt after `ExpectedDate`) and compare the inspections: POs, units sampled, defects and the defect rate in percent (two decimals). Aggregate the receipts per PO first.

**Reference answer**

```sql
WITH r AS (
    SELECT l.PurchaseOrderID, MAX(m.MovementDate) AS Received
    FROM retail_supply_chain.PurchaseOrderLines l
    JOIN retail_supply_chain.StockMovements m ON m.MovementID = l.ReceiptMovementID
    GROUP BY l.PurchaseOrderID
)
SELECT CASE WHEN r.Received > po.ExpectedDate THEN 'Late' ELSE 'On time' END AS Delivery, COUNT(*) AS POs,
       SUM(q.SampleSize) AS Sampled, SUM(q.DefectsFound) AS Defects,
       CAST(100.0 * SUM(q.DefectsFound) / SUM(q.SampleSize) AS DECIMAL(5,2)) AS DefectPct
FROM retail_supply_chain.QualityInspections q
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = q.PurchaseOrderID
JOIN r ON r.PurchaseOrderID = po.PurchaseOrderID
GROUP BY CASE WHEN r.Received > po.ExpectedDate THEN 'Late' ELSE 'On time' END
ORDER BY Delivery;
```

**Result on the full data:** 2 rows:

| Delivery | POs | Sampled | Defects | DefectPct |
|---|---|---|---|---|
| Late | 38 | 760 | 44 | 5.79 |
| On time | 12 | 240 | 14 | 5.83 |

### RETAIL_SUPPLY_CHAIN-FULL-A08: Movement value by region and category

*Pivot*

Pivot the Closed movement value by warehouse region (rows) and category (columns Receipt, Dispatch, Return), with the dispatch share of receipts in percent (one decimal).

**Reference answer**

```sql
SELECT w.Region,
       SUM(CASE WHEN m.MovementCategory = 'A' THEN m.MovementValue ELSE 0 END) AS Receipts,
       SUM(CASE WHEN m.MovementCategory = 'B' THEN m.MovementValue ELSE 0 END) AS Dispatches,
       SUM(CASE WHEN m.MovementCategory = 'C' THEN m.MovementValue ELSE 0 END) AS Returns,
       CAST(100.0 * SUM(CASE WHEN m.MovementCategory = 'B' THEN m.MovementValue ELSE 0 END)
            / SUM(CASE WHEN m.MovementCategory = 'A' THEN m.MovementValue ELSE 0 END) AS DECIMAL(5,1)) AS DispatchPct
FROM retail_supply_chain.StockMovements m
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = m.WarehouseID
WHERE m.Status = 'Closed'
GROUP BY w.Region
ORDER BY Receipts DESC;
```

**Result on the full data:** 4 rows:

| Region | Receipts | Dispatches | Returns | DispatchPct |
|---|---|---|---|---|
| South | 43843.90 | 11079.51 | 461.39 | 25.3 |
| North | 25109.80 | 7172.86 | 289.71 | 28.6 |
| West | 23007.16 | 7089.28 | 847.67 | 30.8 |
| East | 16803.42 | 5650.72 | 257.52 | 33.6 |

### RETAIL_SUPPLY_CHAIN-FULL-A09: ABC analysis of dispatched value

*Stock*

Rank the products by Closed dispatch value. With a running `SUM() OVER` share of the total, class them `A` (running share up to 80%), `B` (up to 95%) and `C` (the rest). Per class: products, value and share in percent (one decimal).

**Reference answer**

```sql
WITH v AS (
    SELECT ProductID, SUM(MovementValue) AS Value
    FROM retail_supply_chain.StockMovements
    WHERE MovementCategory = 'B' AND Status = 'Closed'
    GROUP BY ProductID
),
r AS (
    SELECT ProductID, Value,
           100.0 * SUM(Value) OVER (ORDER BY Value DESC, ProductID ROWS UNBOUNDED PRECEDING) / SUM(Value) OVER () AS RunningPct
    FROM v
)
SELECT CASE WHEN RunningPct <= 80 THEN 'A' WHEN RunningPct <= 95 THEN 'B' ELSE 'C' END AS Class,
       COUNT(*) AS Products, SUM(Value) AS Value,
       CAST(100.0 * SUM(Value) / (SELECT SUM(Value) FROM v) AS DECIMAL(5,1)) AS SharePct
FROM r
GROUP BY CASE WHEN RunningPct <= 80 THEN 'A' WHEN RunningPct <= 95 THEN 'B' ELSE 'C' END
ORDER BY Class;
```

**Result on the full data:** 3 rows:

| Class | Products | Value | SharePct |
|---|---|---|---|
| A | 58 | 24771.07 | 79.9 |
| B | 24 | 4554.06 | 14.7 |
| C | 18 | 1667.24 | 5.4 |

### RETAIL_SUPPLY_CHAIN-FULL-A10: Shrinkage by warehouse

*Counts*

Value the cycle count variances at the product `UnitCost`. Per warehouse with a difference: counts, the net units and the net value (negative = missing stock). Return them from the largest loss.

**Reference answer**

```sql
SELECT w.WarehouseName, COUNT(*) AS Counts, SUM(c.CountedQuantity - c.SystemQuantity) AS NetUnits,
       SUM((c.CountedQuantity - c.SystemQuantity) * p.UnitCost) AS NetValue
FROM retail_supply_chain.CycleCounts c
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = c.WarehouseID
JOIN retail_supply_chain.Products p ON p.ProductID = c.ProductID
WHERE c.CountedQuantity <> c.SystemQuantity
GROUP BY w.WarehouseName
ORDER BY NetValue, w.WarehouseName;
```

**Result on the full data:** 16 rows; the first 5:

| WarehouseName | Counts | NetUnits | NetValue |
|---|---|---|---|
| Seattle Store Replenishment Depot | 1 | -3 | -69.51 |
| Detroit Store Replenishment Depot | 1 | -3 | -52.11 |
| Madison Store Replenishment Depot | 1 | -2 | -40.02 |
| Charlotte Store Replenishment Depot | 2 | -2 | -33.73 |
| Charlotte Fulfillment Center | 1 | -3 | -29.28 |

### RETAIL_SUPPLY_CHAIN-FULL-A11: Below reorder with nothing on order

*Stock*

For balances below their reorder level, check whether supply is on the way: units on Confirmed PO lines into that warehouse (Bought) or Planned / InProgress runs for that warehouse (Made). Per sourcing: balances below reorder, those with open supply and those with none. Aggregate the open supply per warehouse and product first.

**Reference answer**

```sql
WITH s AS (
    SELECT po.WarehouseID, l.ProductID, SUM(l.OrderedUnits) AS Units
    FROM retail_supply_chain.PurchaseOrderLines l
    JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
    WHERE po.PoStatus = 'Confirmed'
    GROUP BY po.WarehouseID, l.ProductID
    UNION ALL
    SELECT WarehouseID, ProductID, SUM(PlannedUnits)
    FROM retail_supply_chain.ProductionOrders
    WHERE ProductionStatus IN ('Planned', 'InProgress')
    GROUP BY WarehouseID, ProductID
),
o AS (SELECT WarehouseID, ProductID, SUM(Units) AS OpenUnits FROM s GROUP BY WarehouseID, ProductID)
SELECT p.Sourcing, COUNT(*) AS BelowReorder,
       SUM(CASE WHEN o.OpenUnits IS NOT NULL THEN 1 ELSE 0 END) AS WithOpenSupply,
       SUM(CASE WHEN o.OpenUnits IS NULL THEN 1 ELSE 0 END) AS NothingOnOrder
FROM retail_supply_chain.StockBalances b
JOIN retail_supply_chain.Products p ON p.ProductID = b.ProductID
LEFT JOIN o ON o.WarehouseID = b.WarehouseID AND o.ProductID = b.ProductID
WHERE b.QuantityOnHand < b.ReorderLevel
GROUP BY p.Sourcing
ORDER BY p.Sourcing;
```

**Result on the full data:** 2 rows:

| Sourcing | BelowReorder | WithOpenSupply | NothingOnOrder |
|---|---|---|---|
| Bought | 22 | 1 | 21 |
| Made | 18 | 8 | 10 |

### RETAIL_SUPPLY_CHAIN-FULL-A12: Receipts week by week

*Calendar*

Build the 22 weeks from Monday 1 January to Sunday 2 June 2024 with a recursive CTE, count the Closed receipts and units per week (a receipt belongs to the week whose Monday is on or before it: a half-open range), and add the running units with `SUM() OVER`. Weeks without a receipt must still appear.

**Reference answer**

```sql
WITH weeks AS (
    SELECT CAST('2024-01-01' AS DATE) AS WeekStart, 1 AS WeekNo
    UNION ALL
    SELECT DATEADD(day, 7, WeekStart), WeekNo + 1 FROM weeks WHERE WeekNo < 22
)
SELECT w.WeekNo, w.WeekStart, COUNT(m.MovementID) AS Receipts, COALESCE(SUM(m.MovedUnits), 0) AS Units,
       SUM(COALESCE(SUM(m.MovedUnits), 0)) OVER (ORDER BY w.WeekNo) AS RunningUnits
FROM weeks w
LEFT JOIN retail_supply_chain.StockMovements m
       ON m.MovementCategory = 'A' AND m.Status = 'Closed'
      AND m.MovementDate >= w.WeekStart AND m.MovementDate < DATEADD(day, 7, w.WeekStart)
GROUP BY w.WeekNo, w.WeekStart
ORDER BY w.WeekNo;
```

**Result on the full data:** 22 rows; the first 5:

| WeekNo | WeekStart | Receipts | Units | RunningUnits |
|---|---|---|---|---|
| 1 | 2024-01-01 | 5 | 290 | 290 |
| 2 | 2024-01-08 | 5 | 305 | 595 |
| 3 | 2024-01-15 | 4 | 210 | 805 |
| 4 | 2024-01-22 | 5 | 278 | 1083 |
| 5 | 2024-01-29 | 4 | 284 | 1367 |

### RETAIL_SUPPLY_CHAIN-FULL-A13: Efficiency by producing warehouse

*Production*

For Completed runs, compare the actual material cost (used quantity × material cost) with `PlannedCost`. Per warehouse: runs, planned cost, actual cost and the overrun in percent (two decimals). Return the five largest overruns.

**Reference answer**

```sql
WITH u AS (
    SELECT u.ProductionOrderID, SUM(u.QuantityUsed * m.UnitCost) AS ActualCost
    FROM retail_supply_chain.MaterialUsage u JOIN retail_supply_chain.Materials m ON m.MaterialID = u.MaterialID
    GROUP BY u.ProductionOrderID
)
SELECT w.WarehouseName, COUNT(*) AS Runs, SUM(po.PlannedCost) AS PlannedCost, CAST(SUM(u.ActualCost) AS DECIMAL(12,2)) AS ActualCost,
       CAST(100.0 * (SUM(u.ActualCost) - SUM(po.PlannedCost)) / SUM(po.PlannedCost) AS DECIMAL(6,2)) AS OverrunPct
FROM retail_supply_chain.ProductionOrders po
JOIN u ON u.ProductionOrderID = po.ProductionOrderID
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = po.WarehouseID
WHERE po.ProductionStatus = 'Completed'
GROUP BY w.WarehouseName
ORDER BY OverrunPct DESC, w.WarehouseName
OFFSET 0 ROWS FETCH NEXT 5 ROWS ONLY;
```

**Result on the full data:** 5 rows:

| WarehouseName | Runs | PlannedCost | ActualCost | OverrunPct |
|---|---|---|---|---|
| Austin Fulfillment Center | 2 | 1113.20 | 1159.96 | 4.20 |
| Miami Fulfillment Center | 2 | 1669.80 | 1734.93 | 3.90 |
| Boise Store Replenishment Depot | 2 | 1319.89 | 1370.70 | 3.85 |
| Sacramento Store Replenishment Depot | 1 | 1013.76 | 1052.07 | 3.78 |
| Seattle Store Replenishment Depot | 2 | 3268.64 | 3389.42 | 3.70 |

### RETAIL_SUPPLY_CHAIN-FULL-A14: Returns against dispatches

*Returns*

Per Bought product with returns: units dispatched (Closed), units returned (all statuses) and returned units as a percent of dispatched (one decimal, NULL when never dispatched). Aggregate each side first and return the ten highest.

**Reference answer**

```sql
WITH d AS (SELECT ProductID, SUM(MovedUnits) AS Dispatched FROM retail_supply_chain.StockMovements
           WHERE MovementCategory = 'B' AND Status = 'Closed' GROUP BY ProductID),
r AS (SELECT ProductID, SUM(MovedUnits) AS Returned FROM retail_supply_chain.StockMovements
      WHERE MovementCategory = 'C' GROUP BY ProductID)
SELECT p.SKU, p.ProductName, COALESCE(d.Dispatched, 0) AS Dispatched, r.Returned,
       CAST(100.0 * r.Returned / NULLIF(d.Dispatched, 0) AS DECIMAL(7,1)) AS ReturnPct
FROM r
JOIN retail_supply_chain.Products p ON p.ProductID = r.ProductID
LEFT JOIN d ON d.ProductID = r.ProductID
ORDER BY ReturnPct DESC, p.SKU
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SKU | ProductName | Dispatched | Returned | ReturnPct |
|---|---|---|---|---|
| HOME-00008 | Insulated Water Bottle 750ml - Sand | 7 | 73 | 1042.9 |
| HOME-00032 | A5 Hardcover Notebook - Sage | 6 | 58 | 966.7 |
| HOME-00019 | Ceramic Coffee Mug 350ml - Slate | 6 | 57 | 950 |
| HOME-00039 | Yoga Mat 6mm - Slate | 7 | 64 | 914.3 |
| HOME-00028 | LED Desk Lamp - Sand | 8 | 73 | 912.5 |

**Teaching note:** Returned units far above dispatched ones mean the returns come from stock shipped before 2024 (or through another channel): the movements alone cannot explain them.

### RETAIL_SUPPLY_CHAIN-FULL-A15: Stock turnover by warehouse

*Stock*

Turnover = Closed dispatch value / average stock value, where the average is (opening value + closing value) / 2 at unit cost. Per warehouse with dispatches: dispatch value, average stock value and turnover (three decimals). Return the five slowest and the five fastest with `UNION ALL`.

**Reference answer**

```sql
WITH v AS (
    SELECT b.WarehouseID, SUM((b.OpeningQuantity + b.QuantityOnHand) * p.UnitCost) / 2 AS AvgStock
    FROM retail_supply_chain.StockBalances b JOIN retail_supply_chain.Products p ON p.ProductID = b.ProductID
    GROUP BY b.WarehouseID
),
d AS (SELECT WarehouseID, SUM(MovementValue) AS Dispatched FROM retail_supply_chain.StockMovements
      WHERE MovementCategory = 'B' AND Status = 'Closed' GROUP BY WarehouseID),
t AS (
    SELECT w.WarehouseName, d.Dispatched, CAST(v.AvgStock AS DECIMAL(12,2)) AS AvgStock,
           CAST(d.Dispatched / v.AvgStock AS DECIMAL(6,3)) AS Turnover,
           ROW_NUMBER() OVER (ORDER BY d.Dispatched / v.AvgStock, w.WarehouseName) AS SlowRank,
           ROW_NUMBER() OVER (ORDER BY d.Dispatched / v.AvgStock DESC, w.WarehouseName) AS FastRank
    FROM d JOIN v ON v.WarehouseID = d.WarehouseID JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = d.WarehouseID
)
SELECT 'Slowest' AS Grp, WarehouseName, Dispatched, AvgStock, Turnover FROM t WHERE SlowRank <= 5
UNION ALL
SELECT 'Fastest', WarehouseName, Dispatched, AvgStock, Turnover FROM t WHERE FastRank <= 5
ORDER BY Grp DESC, Turnover;
```

**Result on the full data:** 10 rows; the first 5:

| Grp | WarehouseName | Dispatched | AvgStock | Turnover |
|---|---|---|---|---|
| Slowest | Chicago Fulfillment Center | 190.05 | 2697.05 | 0.070 |
| Slowest | Charlotte Store Replenishment Depot | 397.29 | 4419.97 | 0.090 |
| Slowest | Atlanta Store Replenishment Depot | 580.86 | 6363.39 | 0.091 |
| Slowest | Richmond Store Replenishment Depot | 366.95 | 4037.27 | 0.091 |
| Slowest | Columbus Store Replenishment Depot | 521.91 | 5393.80 | 0.097 |

## Expert

### RETAIL_SUPPLY_CHAIN-FULL-E01: A movement fact view

*Reporting layer*

Create the view `retail_supply_chain.vw_MovementFacts` with **one row per stock movement**: `MovementID`,
`MovementReference`, `MovementDate`, `Category`, `Direction`, `Status`, `Warehouse`, `Region`, `SKU`, `Sourcing`,
`Supplier`, `Units`, `Value`, `SignedUnits` (+ IN, − OUT, 0 unless Closed), `PoNumber` (NULL unless it received a PO
line), `ProductionReference` (NULL unless a production receipt), `Store` (NULL unless a dispatch) and `DaysLate`
(receipt date − PO expected date, NULL when not a PO receipt). Then query it: per `Category`, movements, units, value,
signed units, PO receipts, production receipts and the average days late (two decimals).

Acceptance checks: the view has 240 rows and its `SUM(SignedUnits)` equals Σ `QuantityOnHand` − Σ `OpeningQuantity`;
the query returns 3 rows, and the first one is: Category = Receipt, Movements = 100, Units = 7952, Value = 108764.28, SignedUnits = 7952, PoReceipts = 50, ProductionReceipts = 50, AvgDaysLate = 1.58.

**Reference answer**

```sql
CREATE VIEW retail_supply_chain.vw_MovementFacts AS
WITH pl AS (
    SELECT l.ReceiptMovementID, MIN(po.PoNumber) AS PoNumber, MIN(po.ExpectedDate) AS ExpectedDate
    FROM retail_supply_chain.PurchaseOrderLines l
    JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
    WHERE l.ReceiptMovementID IS NOT NULL
    GROUP BY l.ReceiptMovementID
)
SELECT m.MovementID, m.MovementReference, m.MovementDate,
       CASE m.MovementCategory WHEN 'A' THEN 'Receipt' WHEN 'B' THEN 'Dispatch' ELSE 'Return' END AS Category,
       m.Direction, m.Status, w.WarehouseName AS Warehouse, w.Region, p.SKU, p.Sourcing, s.SupplierName AS Supplier,
       m.MovedUnits AS Units, m.MovementValue AS Value,
       CASE WHEN m.Status <> 'Closed' THEN 0 WHEN m.Direction = 'IN' THEN m.MovedUnits ELSE -m.MovedUnits END AS SignedUnits,
       pl.PoNumber, po.ProductionReference, st.StoreName AS Store,
       DATEDIFF(day, pl.ExpectedDate, m.MovementDate) AS DaysLate
FROM retail_supply_chain.StockMovements m
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = m.WarehouseID
JOIN retail_supply_chain.Products p ON p.ProductID = m.ProductID
LEFT JOIN retail_supply_chain.Suppliers s ON s.SupplierID = m.SupplierID
LEFT JOIN pl ON pl.ReceiptMovementID = m.MovementID
LEFT JOIN retail_supply_chain.ProductionOrders po ON po.ProductionOrderID = m.ProductionOrderID
LEFT JOIN retail_supply_chain.DispatchDestinations d ON d.MovementID = m.MovementID
LEFT JOIN retail_supply_chain.Stores st ON st.StoreID = d.StoreID;
GO
SELECT Category, COUNT(*) AS Movements, SUM(Units) AS Units, SUM(Value) AS Value, SUM(SignedUnits) AS SignedUnits,
       COUNT(PoNumber) AS PoReceipts, COUNT(ProductionReference) AS ProductionReceipts,
       CAST(AVG(1.0 * DaysLate) AS DECIMAL(5,2)) AS AvgDaysLate
FROM retail_supply_chain.vw_MovementFacts
GROUP BY Category
ORDER BY Value DESC;
```

**Result on the full data:** 3 rows:

| Category | Movements | Units | Value | SignedUnits | PoReceipts | ProductionReceipts | AvgDaysLate |
|---|---|---|---|---|---|---|---|
| Receipt | 100 | 7952 | 108764.28 | 7952 | 50 | 50 | 1.58 |
| Return | 40 | 2455 | 36023.11 | 173 | 0 | 0 | NULL |
| Dispatch | 100 | 2245 | 30992.37 | -2245 | 0 | 0 | NULL |

### RETAIL_SUPPLY_CHAIN-FULL-E02: A supplier scorecard

*Suppliers*

One row per outside supplier with a received PO: `SupplierName`, `LeadTimeDays`, `POs`, `Lines`,
`UnitsReceived`, `OnTimePct` (lines received on or before `ExpectedDate`, one decimal), `AvgDaysLate` (of late
lines, one decimal, NULL when none), `DefectPct` (inspections, two decimals), `AboveContract` (units × (paid −
contract)) and `ApprovedProducts`. Score = `OnTimePct` − 2 × `DefectPct` − `AboveContract` / 10; return the ten
lowest scores. Aggregate each source separately.

Acceptance checks: 10 rows; the first is SupplierName = Clearwater Retail Supply, LeadTimeDays = 7, POs = 1, Lines = 1, UnitsReceived = 77, OnTimePct = 0, AvgDaysLate = 3, DefectPct = 25, AboveContract = 32.34, ApprovedProducts = 4, Score = -53.23.

**Reference answer**

```sql
WITH l AS (
    SELECT po.SupplierID, COUNT(DISTINCT po.PurchaseOrderID) AS POs, COUNT(*) AS Lines, SUM(l.ReceivedUnits) AS UnitsReceived,
           100.0 * SUM(CASE WHEN m.MovementDate <= po.ExpectedDate THEN 1 ELSE 0 END) / COUNT(*) AS OnTimePct,
           AVG(CASE WHEN m.MovementDate > po.ExpectedDate THEN 1.0 * DATEDIFF(day, po.ExpectedDate, m.MovementDate) END) AS AvgDaysLate,
           SUM(l.OrderedUnits * (l.UnitCost - sp.ContractUnitCost)) AS AboveContract
    FROM retail_supply_chain.PurchaseOrderLines l
    JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
    JOIN retail_supply_chain.StockMovements m ON m.MovementID = l.ReceiptMovementID
    JOIN retail_supply_chain.SupplierProducts sp ON sp.SupplierID = po.SupplierID AND sp.ProductID = l.ProductID
    GROUP BY po.SupplierID
),
q AS (
    SELECT po.SupplierID, 100.0 * SUM(q.DefectsFound) / SUM(q.SampleSize) AS DefectPct
    FROM retail_supply_chain.QualityInspections q
    JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = q.PurchaseOrderID
    GROUP BY po.SupplierID
),
a AS (SELECT SupplierID, COUNT(*) AS ApprovedProducts FROM retail_supply_chain.SupplierProducts GROUP BY SupplierID),
card AS (
    SELECT s.SupplierName, s.LeadTimeDays, l.POs, l.Lines, l.UnitsReceived, CAST(l.OnTimePct AS DECIMAL(5,1)) AS OnTimePct,
           CAST(l.AvgDaysLate AS DECIMAL(4,1)) AS AvgDaysLate, CAST(COALESCE(q.DefectPct, 0) AS DECIMAL(5,2)) AS DefectPct,
           l.AboveContract, COALESCE(a.ApprovedProducts, 0) AS ApprovedProducts,
           CAST(l.OnTimePct - 2 * COALESCE(q.DefectPct, 0) - l.AboveContract / 10 AS DECIMAL(7,2)) AS Score
    FROM l
    JOIN retail_supply_chain.Suppliers s ON s.SupplierID = l.SupplierID
    LEFT JOIN q ON q.SupplierID = l.SupplierID
    LEFT JOIN a ON a.SupplierID = l.SupplierID
)
SELECT *
FROM card
ORDER BY Score, SupplierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SupplierName | LeadTimeDays | POs | Lines | UnitsReceived | OnTimePct | AvgDaysLate | DefectPct | AboveContract | ApprovedProducts | Score |
|---|---|---|---|---|---|---|---|---|---|---|
| Clearwater Retail Supply | 7 | 1 | 1 | 77 | 0 | 3 | 25 | 32.34 | 4 | -53.23 |
| Blue Heron Home Goods | 21 | 1 | 1 | 71 | 0 | 1 | 25 | 22.01 | 3 | -52.20 |
| Stonebridge Retail Supply | 7 | 1 | 1 | 76 | 0 | 2 | 25 | 6.08 | 1 | -50.61 |
| Willow Brook Retail Supply | 21 | 1 | 1 | 61 | 0 | 2 | 25 | 1.83 | 1 | -50.18 |
| Oak Harbor Retail Supply | 10 | 1 | 1 | 93 | 0 | 1 | 10 | 41.85 | 1 | -24.19 |

### RETAIL_SUPPLY_CHAIN-FULL-E03: Warehouse 360

*Warehouses*

Create the view `retail_supply_chain.vw_Warehouse360` with **one row per warehouse** (all 50):
`WarehouseName`, `Region`, `Products`, `OnHand`, `StockValue` (at unit cost), `BelowReorder`, `ReceiptsIn`,
`DispatchesOut`, `ReturnsPending` (Open or Pending returns), `Counts`, `CountDifferences`, `ShrinkValue` (net count
variance at unit cost), `ActiveStaff`, `RunsCompleted` and a `Flag`: `Count review` when it has 2 or more count
differences, else `Restock` when 2 or more balances are below reorder, else `OK`. Then query it: per `Flag` and
`Region`, warehouses, stock value and shrink value.

Acceptance checks: the view has 50 rows and its `SUM(OnHand)` equals the `StockBalances` total; the query returns
10 rows, and the first one is: Flag = Count review, Region = South, Warehouses = 1, StockValue = 5767.06, ShrinkValue = -33.73.

**Reference answer**

```sql
CREATE VIEW retail_supply_chain.vw_Warehouse360 AS
WITH b AS (
    SELECT b.WarehouseID, COUNT(*) AS Products, SUM(b.QuantityOnHand) AS OnHand, SUM(b.QuantityOnHand * p.UnitCost) AS StockValue,
           SUM(CASE WHEN b.QuantityOnHand < b.ReorderLevel THEN 1 ELSE 0 END) AS BelowReorder
    FROM retail_supply_chain.StockBalances b JOIN retail_supply_chain.Products p ON p.ProductID = b.ProductID
    GROUP BY b.WarehouseID
),
m AS (
    SELECT WarehouseID,
           SUM(CASE WHEN MovementCategory = 'A' AND Status = 'Closed' THEN 1 ELSE 0 END) AS ReceiptsIn,
           SUM(CASE WHEN MovementCategory = 'B' AND Status = 'Closed' THEN 1 ELSE 0 END) AS DispatchesOut,
           SUM(CASE WHEN MovementCategory = 'C' AND Status <> 'Closed' THEN 1 ELSE 0 END) AS ReturnsPending
    FROM retail_supply_chain.StockMovements GROUP BY WarehouseID
),
c AS (
    SELECT c.WarehouseID, COUNT(*) AS Counts, SUM(CASE WHEN c.CountedQuantity <> c.SystemQuantity THEN 1 ELSE 0 END) AS CountDifferences,
           SUM((c.CountedQuantity - c.SystemQuantity) * p.UnitCost) AS ShrinkValue
    FROM retail_supply_chain.CycleCounts c JOIN retail_supply_chain.Products p ON p.ProductID = c.ProductID
    GROUP BY c.WarehouseID
),
e AS (SELECT WarehouseID, COUNT(*) AS ActiveStaff FROM retail_supply_chain.Employees WHERE EmploymentStatus = 'Active' GROUP BY WarehouseID),
r AS (SELECT WarehouseID, COUNT(*) AS RunsCompleted FROM retail_supply_chain.ProductionOrders WHERE ProductionStatus = 'Completed' GROUP BY WarehouseID)
SELECT w.WarehouseName, w.Region, COALESCE(b.Products, 0) AS Products, COALESCE(b.OnHand, 0) AS OnHand,
       COALESCE(b.StockValue, 0) AS StockValue, COALESCE(b.BelowReorder, 0) AS BelowReorder,
       COALESCE(m.ReceiptsIn, 0) AS ReceiptsIn, COALESCE(m.DispatchesOut, 0) AS DispatchesOut,
       COALESCE(m.ReturnsPending, 0) AS ReturnsPending, COALESCE(c.Counts, 0) AS Counts,
       COALESCE(c.CountDifferences, 0) AS CountDifferences, COALESCE(c.ShrinkValue, 0) AS ShrinkValue,
       COALESCE(e.ActiveStaff, 0) AS ActiveStaff, COALESCE(r.RunsCompleted, 0) AS RunsCompleted,
       CASE WHEN COALESCE(c.CountDifferences, 0) >= 2 THEN 'Count review'
            WHEN COALESCE(b.BelowReorder, 0) >= 2 THEN 'Restock' ELSE 'OK' END AS Flag
FROM retail_supply_chain.Warehouses w
LEFT JOIN b ON b.WarehouseID = w.WarehouseID
LEFT JOIN m ON m.WarehouseID = w.WarehouseID
LEFT JOIN c ON c.WarehouseID = w.WarehouseID
LEFT JOIN e ON e.WarehouseID = w.WarehouseID
LEFT JOIN r ON r.WarehouseID = w.WarehouseID;
GO
SELECT Flag, Region, COUNT(*) AS Warehouses, SUM(StockValue) AS StockValue, SUM(ShrinkValue) AS ShrinkValue
FROM retail_supply_chain.vw_Warehouse360
GROUP BY Flag, Region
ORDER BY CASE Flag WHEN 'Count review' THEN 1 WHEN 'Restock' THEN 2 ELSE 3 END, Region;
```

**Result on the full data:** 10 rows; the first 5:

| Flag | Region | Warehouses | StockValue | ShrinkValue |
|---|---|---|---|---|
| Count review | South | 1 | 5767.06 | -33.73 |
| Count review | West | 1 | 3393.45 | -5.77 |
| Restock | East | 1 | 4713.15 | -17.11 |
| Restock | North | 1 | 2608.84 | -14.50 |
| Restock | South | 4 | 17994.58 | 0 |

### RETAIL_SUPPLY_CHAIN-FULL-E04: Product cost and availability

*Products*

One row per product (all 100): `SKU`, `ProductName`, `Sourcing`, `UnitCost`, `SourceCost` (recipe
material cost for Made products, the cheapest contract cost for Bought ones), `CostGapPct` ((unit cost − source cost)
/ unit cost, one decimal), `OnHand`, `Dispatched` (Closed dispatches), `MonthsOfCover` (on hand / (dispatched / 5),
one decimal, NULL when nothing dispatched), `OpenSupply` (units on Confirmed PO lines for Bought products, planned
units of Planned or InProgress runs for Made ones) and a `Flag`: `Reorder now` when cover is under 18 months and
no open supply, else `Watch` when cover is under 24 months, else `OK`. Return the flagged products, Reorder now first,
then by cover.

Acceptance checks: 20 rows; the first is SKU = PL-00025, ProductName = Laundry Bag - Terracotta, Sourcing = Made, UnitCost = 13.89, SourceCost = 10.29, CostGapPct = 25.9, OnHand = 50, Dispatched = 40, MonthsOfCover = 6.3, OpenSupply = 0, Flag = Reorder now.

**Reference answer**

```sql
WITH r AS (
    SELECT b.ProductID, SUM(b.QuantityPerUnit * m.UnitCost) AS RecipeCost
    FROM retail_supply_chain.BillOfMaterials b
    JOIN retail_supply_chain.Materials m ON m.MaterialID = b.MaterialID
    GROUP BY b.ProductID
),
c AS (SELECT ProductID, MIN(ContractUnitCost) AS BestContract FROM retail_supply_chain.SupplierProducts GROUP BY ProductID),
oh AS (SELECT ProductID, SUM(QuantityOnHand) AS OnHand FROM retail_supply_chain.StockBalances GROUP BY ProductID),
d AS (SELECT ProductID, SUM(MovedUnits) AS Dispatched FROM retail_supply_chain.StockMovements
      WHERE MovementCategory = 'B' AND Status = 'Closed' GROUP BY ProductID),
s AS (
    SELECT l.ProductID, SUM(l.OrderedUnits) AS OpenSupply
    FROM retail_supply_chain.PurchaseOrderLines l
    JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
    WHERE po.PoStatus = 'Confirmed' GROUP BY l.ProductID
    UNION ALL
    SELECT ProductID, SUM(PlannedUnits) FROM retail_supply_chain.ProductionOrders
    WHERE ProductionStatus IN ('Planned', 'InProgress') GROUP BY ProductID
),
card AS (
    SELECT p.SKU, p.ProductName, p.Sourcing, p.UnitCost,
           CAST(COALESCE(r.RecipeCost, c.BestContract) AS DECIMAL(10,2)) AS SourceCost,
           CAST(100.0 * (p.UnitCost - COALESCE(r.RecipeCost, c.BestContract)) / p.UnitCost AS DECIMAL(5,1)) AS CostGapPct,
           COALESCE(oh.OnHand, 0) AS OnHand, COALESCE(d.Dispatched, 0) AS Dispatched,
           CAST(COALESCE(oh.OnHand, 0) / (d.Dispatched / 5.0) AS DECIMAL(6,1)) AS MonthsOfCover,
           COALESCE(s.OpenSupply, 0) AS OpenSupply
    FROM retail_supply_chain.Products p
    LEFT JOIN r ON r.ProductID = p.ProductID
    LEFT JOIN c ON c.ProductID = p.ProductID
    LEFT JOIN oh ON oh.ProductID = p.ProductID
    LEFT JOIN d ON d.ProductID = p.ProductID
    LEFT JOIN (SELECT ProductID, SUM(OpenSupply) AS OpenSupply FROM s GROUP BY ProductID) s ON s.ProductID = p.ProductID
),
flagged AS (
    SELECT *, CASE WHEN MonthsOfCover < 18 AND OpenSupply = 0 THEN 'Reorder now'
                   WHEN MonthsOfCover < 24 THEN 'Watch' ELSE 'OK' END AS Flag
    FROM card
)
SELECT *
FROM flagged
WHERE Flag <> 'OK'
ORDER BY CASE Flag WHEN 'Reorder now' THEN 1 ELSE 2 END, MonthsOfCover, SKU;
```

**Result on the full data:** 20 rows; the first 5:

| SKU | ProductName | Sourcing | UnitCost | SourceCost | CostGapPct | OnHand | Dispatched | MonthsOfCover | OpenSupply | Flag |
|---|---|---|---|---|---|---|---|---|---|---|
| PL-00025 | Laundry Bag - Terracotta | Made | 13.89 | 10.29 | 25.9 | 50 | 40 | 6.3 | 0 | Reorder now |
| HOME-00006 | Insulated Water Bottle 750ml - Navy | Bought | 14.47 | 13.78 | 4.8 | 69 | 22 | 15.7 | 0 | Reorder now |
| HOME-00015 | Canvas Daypack 20L - Terracotta | Bought | 28.97 | 27.73 | 4.3 | 64 | 20 | 16 | 0 | Reorder now |
| HOME-00026 | LED Desk Lamp - Navy | Bought | 23.17 | 22.11 | 4.6 | 121 | 37 | 16.4 | 0 | Reorder now |
| PL-00049 | Storage Cube - Slate | Made | 17.11 | 12.67 | 25.9 | 120 | 39 | 15.4 | 60 | Watch |

### RETAIL_SUPPLY_CHAIN-FULL-E05: Monthly inventory value bridge

*Inventory value*

Finance wants the stock value at standard cost month by month: start from the opening value (Σ
`OpeningQuantity` × `UnitCost`), then per month add the Closed receipts and returns, subtract the Closed dispatches,
and carry the closing value forward with `SUM() OVER`. Return per month `Receipts`, `Returns`, `Dispatches`, `Net`
and `ClosingValue`.

Acceptance checks: 11 rows; the first is Month = 2024-01-01, Receipts = 17500.08, Returns = 0, Dispatches = 0, Net = 17500.08, ClosingValue = 175476.38. The last closing value equals Σ `QuantityOnHand` × `UnitCost`.

**Reference answer**

```sql
WITH o AS (
    SELECT SUM(b.OpeningQuantity * p.UnitCost) AS OpeningValue
    FROM retail_supply_chain.StockBalances b JOIN retail_supply_chain.Products p ON p.ProductID = b.ProductID
),
m AS (
    SELECT DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1) AS Month,
           SUM(CASE WHEN MovementCategory = 'A' THEN MovementValue ELSE 0 END) AS Receipts,
           SUM(CASE WHEN MovementCategory = 'C' THEN MovementValue ELSE 0 END) AS Returns,
           SUM(CASE WHEN MovementCategory = 'B' THEN MovementValue ELSE 0 END) AS Dispatches
    FROM retail_supply_chain.StockMovements
    WHERE Status = 'Closed'
    GROUP BY DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1)
)
SELECT m.Month, m.Receipts, m.Returns, m.Dispatches, m.Receipts + m.Returns - m.Dispatches AS Net,
       o.OpeningValue + SUM(m.Receipts + m.Returns - m.Dispatches) OVER (ORDER BY m.Month) AS ClosingValue
FROM m
CROSS JOIN o
ORDER BY m.Month;
```

**Result on the full data:** 11 rows; the first 5:

| Month | Receipts | Returns | Dispatches | Net | ClosingValue |
|---|---|---|---|---|---|
| 2024-01-01 | 17500.08 | 0 | 0 | 17500.08 | 175476.38 |
| 2024-02-01 | 15818.25 | 0 | 0 | 15818.25 | 191294.63 |
| 2024-03-01 | 18273.35 | 0 | 0 | 18273.35 | 209567.98 |
| 2024-04-01 | 25475.40 | 0 | 0 | 25475.40 | 235043.38 |
| 2024-05-01 | 31697.20 | 0 | 0 | 31697.20 | 266740.58 |
