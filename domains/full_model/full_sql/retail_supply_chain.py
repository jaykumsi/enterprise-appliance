"""Maple & Main Supply Chain: SQL questions on the full source system (all 18 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'Maple & Main Supply Chain'
INTRO = ('These questions use the whole Maple & Main Supply Chain source system, not only the course tables: '
         'warehouse staff, purchase orders with their lines and goods-in inspections, the approved supplier '
         'catalogue, the stores the warehouses supply, the January 2025 cycle counts and the stock movement status '
         'history, next to products, recipes, production runs, material usage, stock movements and balances. They '
         'are the questions a buy-and-make supply chain answers every week: do the balances reconcile, what did '
         'production really consume, are suppliers on time and at contract price, which stock runs out first and '
         'which counts are off. Read the [full data dictionary](../../lakehouse/README.md) first. Rules the answers '
         'rely on: `MovementCategory` A = receipt, B = dispatch, C = return; `Direction` is IN or OUT and only Closed '
         'movements change stock; `OpeningQuantity` + the signed Closed movements = `QuantityOnHand`; '
         '`MovementValue` = `MovedUnits` × the product\'s `UnitCost`; products 1-50 are Bought from outside '
         'suppliers, 51-100 are Made in the company plant (supplier 50) from their `BillOfMaterials` recipe and '
         '`PlannedCost` is the recipe material cost; `ExpectedDate` = `OrderDate` + the supplier\'s '
         '`LeadTimeDays`; `SystemQuantity` in a cycle count is the balance on hand.')

CAT = "CASE {c} WHEN 'A' THEN 'Receipt' WHEN 'B' THEN 'Dispatch' ELSE 'Return' END"

RECIPE = '''SELECT b.ProductID, SUM(b.QuantityPerUnit * m.UnitCost) AS RecipeCost
    FROM retail_supply_chain.BillOfMaterials b
    JOIN retail_supply_chain.Materials m ON m.MaterialID = b.MaterialID
    GROUP BY b.ProductID'''

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Network', title='Warehouses and stores per region',
         q='Per `Region`: warehouses and stores. Count each table separately and join the two counts.',
         sql='''WITH w AS (SELECT Region, COUNT(*) AS Warehouses FROM retail_supply_chain.Warehouses GROUP BY Region),
s AS (SELECT Region, COUNT(*) AS Stores FROM retail_supply_chain.Stores GROUP BY Region)
SELECT w.Region, w.Warehouses, COALESCE(s.Stores, 0) AS Stores
FROM w
LEFT JOIN s ON s.Region = w.Region
ORDER BY w.Warehouses DESC''',
         expect=lambda d: d['Warehouses'].sum() == 50 and d['Stores'].sum() == 50),
    dict(level=B, sub='Staff', title='Staff by job title',
         q='Per `JobTitle`: employees and how many are Active, OnLeave and Terminated. Order by employees, most first.',
         sql='''SELECT JobTitle, COUNT(*) AS Employees,
       SUM(CASE WHEN EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS Active,
       SUM(CASE WHEN EmploymentStatus = 'OnLeave' THEN 1 ELSE 0 END) AS OnLeave,
       SUM(CASE WHEN EmploymentStatus = 'Terminated' THEN 1 ELSE 0 END) AS Terminated
FROM retail_supply_chain.Employees
GROUP BY JobTitle
ORDER BY Employees DESC''',
         expect=lambda d: len(d) == 6),
    dict(level=B, sub='Movements', title='Movements by status and category',
         q='Count the stock movements, units and value per `Status`, category (Receipt, Dispatch, Return) and '
           '`Direction`.',
         sql=f'''SELECT Status, {CAT.format(c='MovementCategory')} AS Category, Direction, COUNT(*) AS Movements,
       SUM(MovedUnits) AS Units, SUM(MovementValue) AS Value
FROM retail_supply_chain.StockMovements
GROUP BY Status, MovementCategory, Direction
ORDER BY Status, Category''',
         expect=lambda d: len(d) == 5),
    dict(level=B, sub='Products', title='Bought and made products',
         q='Per `Sourcing`: products, the lowest, highest and average `UnitCost` (two decimals) and the product id '
           'range.',
         sql='''SELECT Sourcing, COUNT(*) AS Products, MIN(UnitCost) AS MinCost, MAX(UnitCost) AS MaxCost,
       CAST(AVG(UnitCost) AS DECIMAL(8,2)) AS AvgCost, MIN(ProductID) AS FirstID, MAX(ProductID) AS LastID
FROM retail_supply_chain.Products
GROUP BY Sourcing
ORDER BY Sourcing''',
         expect=lambda d: len(d) == 2),
    dict(level=B, sub='Suppliers', title='Supplier lead times',
         q='Bucket the suppliers by `LeadTimeDays`: `1 week or less`, `8-14 days`, `15+ days`. Per bucket: suppliers '
           'and the products they are approved for in `SupplierProducts`.',
         sql='''WITH s AS (
    SELECT s.SupplierID, s.LeadTimeDays, COUNT(sp.SupplierProductID) AS Products
    FROM retail_supply_chain.Suppliers s
    LEFT JOIN retail_supply_chain.SupplierProducts sp ON sp.SupplierID = s.SupplierID
    GROUP BY s.SupplierID, s.LeadTimeDays
)
SELECT CASE WHEN LeadTimeDays <= 7 THEN '1 week or less' WHEN LeadTimeDays <= 14 THEN '8-14 days' ELSE '15+ days' END AS LeadTime,
       COUNT(*) AS Suppliers, SUM(Products) AS ApprovedProducts
FROM s
GROUP BY CASE WHEN LeadTimeDays <= 7 THEN '1 week or less' WHEN LeadTimeDays <= 14 THEN '8-14 days' ELSE '15+ days' END
ORDER BY MIN(LeadTimeDays)''',
         expect=lambda d: d['Suppliers'].sum() == 50),
    dict(level=B, sub='Materials', title='Most used materials',
         q='Per material: the recipes (`BillOfMaterials` rows) it appears in and its `UnitCost`. Return the ten used '
           'in the most recipes.',
         sql='''SELECT m.MaterialCode, m.MaterialName, m.UnitCost, COUNT(*) AS Recipes
FROM retail_supply_chain.BillOfMaterials b
JOIN retail_supply_chain.Materials m ON m.MaterialID = b.MaterialID
GROUP BY m.MaterialCode, m.MaterialName, m.UnitCost
ORDER BY Recipes DESC, m.MaterialCode
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=B, sub='Production', title='Production runs by status',
         q='Per `ProductionStatus`: runs, planned units, planned cost and the first and last `StartDate`.',
         sql='''SELECT ProductionStatus, COUNT(*) AS Runs, SUM(PlannedUnits) AS Units, SUM(PlannedCost) AS PlannedCost,
       MIN(StartDate) AS FirstStart, MAX(StartDate) AS LastStart
FROM retail_supply_chain.ProductionOrders
GROUP BY ProductionStatus
ORDER BY FirstStart''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Purchasing', title='Purchase orders by status',
         q='Per `PoStatus`: purchase orders, lines, units ordered and units received. Count the lines per order '
           'first.',
         sql='''WITH l AS (
    SELECT PurchaseOrderID, COUNT(*) AS Lines, SUM(OrderedUnits) AS Ordered, SUM(ReceivedUnits) AS Received
    FROM retail_supply_chain.PurchaseOrderLines GROUP BY PurchaseOrderID
)
SELECT po.PoStatus, COUNT(*) AS POs, SUM(l.Lines) AS Lines, SUM(l.Ordered) AS Ordered, SUM(l.Received) AS Received
FROM retail_supply_chain.PurchaseOrders po
JOIN l ON l.PurchaseOrderID = po.PurchaseOrderID
GROUP BY po.PoStatus
ORDER BY POs DESC''',
         expect=lambda d: d['POs'].sum() == 75),
    dict(level=B, sub='Quality', title='Goods-in inspections',
         q='Per `InspectionResult`: inspections, units sampled, defects found and the defect rate in percent (two '
           'decimals).',
         sql='''SELECT InspectionResult, COUNT(*) AS Inspections, SUM(SampleSize) AS Sampled, SUM(DefectsFound) AS Defects,
       CAST(100.0 * SUM(DefectsFound) / SUM(SampleSize) AS DECIMAL(5,2)) AS DefectPct
FROM retail_supply_chain.QualityInspections
GROUP BY InspectionResult
ORDER BY Inspections DESC''',
         expect=lambda d: len(d) == 2),
    dict(level=B, sub='Movements', title='Movements per month',
         q='Per month of `MovementDate` (its first day): movements, units and value, with the category of the month '
           '(each month has one).',
         sql=f'''SELECT DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1) AS Month,
       MIN({CAT.format(c='MovementCategory')}) AS Category, COUNT(*) AS Movements, SUM(MovedUnits) AS Units,
       SUM(MovementValue) AS Value
FROM retail_supply_chain.StockMovements
GROUP BY DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1)
ORDER BY Month''',
         note='January to May are receipts, June to October dispatches, November and December returns: a training '
              'calendar, not a real one.',
         expect=lambda d: len(d) == 12),
    dict(level=B, sub='Suppliers', title='How many suppliers per product',
         q='From `SupplierProducts`: count the approved suppliers per Bought product, then the products per number of '
           'suppliers.',
         sql='''WITH p AS (SELECT ProductID, COUNT(*) AS Suppliers FROM retail_supply_chain.SupplierProducts GROUP BY ProductID)
SELECT Suppliers, COUNT(*) AS Products
FROM p
GROUP BY Suppliers
ORDER BY Suppliers''',
         expect=lambda d: d['Products'].sum() == 50),
    dict(level=B, sub='Stock', title='Stock below reorder level',
         q='Per warehouse region: balances, those below their `ReorderLevel` and the units on hand.',
         sql='''SELECT w.Region, COUNT(*) AS Balances,
       SUM(CASE WHEN b.QuantityOnHand < b.ReorderLevel THEN 1 ELSE 0 END) AS BelowReorder,
       SUM(b.QuantityOnHand) AS OnHand
FROM retail_supply_chain.StockBalances b
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = b.WarehouseID
GROUP BY w.Region
ORDER BY BelowReorder DESC''',
         expect=lambda d: d['BelowReorder'].sum() == 40),
    dict(level=B, sub='Counts', title='Cycle count results',
         q='Summarize `CycleCounts`: counts, counts that differ from the system, units over, units short and the net '
           'variance (counted − system).',
         sql='''SELECT COUNT(*) AS Counts,
       SUM(CASE WHEN CountedQuantity <> SystemQuantity THEN 1 ELSE 0 END) AS Differences,
       SUM(CASE WHEN CountedQuantity > SystemQuantity THEN CountedQuantity - SystemQuantity ELSE 0 END) AS UnitsOver,
       SUM(CASE WHEN CountedQuantity < SystemQuantity THEN SystemQuantity - CountedQuantity ELSE 0 END) AS UnitsShort,
       SUM(CountedQuantity - SystemQuantity) AS NetVariance
FROM retail_supply_chain.CycleCounts''',
         expect=lambda d: d.iloc[0]['Counts'] == 60),
    dict(level=B, sub='Status history', title='Workflow transitions',
         q='Count the rows of `StockMovementStatusHistory` per transition (`(new)` when the from-status is NULL), with '
           'the first and last `ChangedAt`.',
         sql='''SELECT CONCAT(COALESCE(FromStatus, '(new)'), ' -> ', ToStatus) AS Transition, COUNT(*) AS Changes,
       MIN(ChangedAt) AS First, MAX(ChangedAt) AS Last
FROM retail_supply_chain.StockMovementStatusHistory
GROUP BY COALESCE(FromStatus, '(new)'), ToStatus
ORDER BY Changes DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Stores', title='Stores never supplied',
         q='List the stores that never received a dispatch (`DispatchDestinations`), with city and region.',
         sql='''SELECT s.StoreCode, s.StoreName, s.City, s.Region
FROM retail_supply_chain.Stores s
WHERE NOT EXISTS (SELECT 1 FROM retail_supply_chain.DispatchDestinations d WHERE d.StoreID = s.StoreID)
ORDER BY s.StoreCode''',
         expect=lambda d: len(d) == 6),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Reconciliation', title='Do the balances reconcile?',
         q='Sum the Closed movements per warehouse and product (+ for IN, − for OUT) and check `OpeningQuantity` + '
           'net = `QuantityOnHand`. Per region: balances, opening, net movement, on hand and mismatches.',
         sql='''WITH m AS (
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
ORDER BY OnHand DESC''',
         expect=lambda d: d['Mismatches'].sum() == 0),
    dict(level=I, sub='Reconciliation', title='Movement values at standard cost',
         q='Check that every `MovementValue` equals `MovedUnits` × the product\'s `UnitCost`. Per category and '
           'sourcing: movements, value and mismatches.',
         sql=f'''SELECT {CAT.format(c='m.MovementCategory')} AS Category, p.Sourcing, COUNT(*) AS Movements, SUM(m.MovementValue) AS Value,
       SUM(CASE WHEN m.MovementValue <> m.MovedUnits * p.UnitCost THEN 1 ELSE 0 END) AS Mismatches
FROM retail_supply_chain.StockMovements m
JOIN retail_supply_chain.Products p ON p.ProductID = m.ProductID
GROUP BY m.MovementCategory, p.Sourcing
ORDER BY Category, p.Sourcing''',
         expect=lambda d: d['Mismatches'].sum() == 0),
    dict(level=I, sub='Production', title='Planned cost from the recipe',
         q='Compute each Made product\'s recipe cost (Σ `QuantityPerUnit` × material `UnitCost`) and check '
           '`PlannedCost` = recipe cost × `PlannedUnits` (rounded to cents). Per status: runs and mismatches, and the '
           'average ratio recipe cost / product `UnitCost` (three decimals).',
         sql=f'''WITH r AS (
    {RECIPE}
)
SELECT po.ProductionStatus, COUNT(*) AS Runs,
       SUM(CASE WHEN ROUND(r.RecipeCost * po.PlannedUnits, 2) <> po.PlannedCost THEN 1 ELSE 0 END) AS Mismatches,
       CAST(AVG(r.RecipeCost / p.UnitCost) AS DECIMAL(6,3)) AS RecipeToStandard
FROM retail_supply_chain.ProductionOrders po
JOIN r ON r.ProductID = po.ProductID
JOIN retail_supply_chain.Products p ON p.ProductID = po.ProductID
GROUP BY po.ProductionStatus
ORDER BY Runs DESC''',
         note='The standard `UnitCost` of a Made product is higher than its material cost: it includes labour and '
              'overhead.',
         expect=lambda d: d['Mismatches'].sum() == 0),
    dict(level=I, sub='Production', title='Material waste',
         q='For Completed runs, compare the material used with the recipe (`QuantityPerUnit` × `PlannedUnits`). Per '
           'material: runs, planned quantity, used quantity and waste in percent (two decimals). Return the ten '
           'materials with the most waste.',
         sql='''WITH u AS (SELECT ProductionOrderID, MaterialID, SUM(QuantityUsed) AS Used FROM retail_supply_chain.MaterialUsage GROUP BY ProductionOrderID, MaterialID)
SELECT m.MaterialName, COUNT(*) AS Runs, SUM(b.QuantityPerUnit * po.PlannedUnits) AS Planned, SUM(u.Used) AS Used,
       CAST(100.0 * (SUM(u.Used) - SUM(b.QuantityPerUnit * po.PlannedUnits)) / SUM(b.QuantityPerUnit * po.PlannedUnits) AS DECIMAL(6,2)) AS WastePct
FROM retail_supply_chain.ProductionOrders po
JOIN retail_supply_chain.BillOfMaterials b ON b.ProductID = po.ProductID
JOIN u ON u.ProductionOrderID = po.ProductionOrderID AND u.MaterialID = b.MaterialID
JOIN retail_supply_chain.Materials m ON m.MaterialID = b.MaterialID
WHERE po.ProductionStatus = 'Completed'
GROUP BY m.MaterialName
ORDER BY WastePct DESC, m.MaterialName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Purchasing', title='Were the receipts on time?',
         q='Join each received PO line to its receipt movement. Per supplier lead-time bucket (`1 week or less`, '
           '`8-14 days`, `15+ days`): lines, lines received after `ExpectedDate`, and the average days late of those '
           '(one decimal).',
         sql='''WITH l AS (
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
ORDER BY MIN(LeadTimeDays)''',
         expect=lambda d: d['Lines'].sum() == 50 and d['Late'].sum() == 38),
    dict(level=I, sub='Purchasing', title='Paying above the contract price',
         q='Compare each PO line\'s `UnitCost` with the supplier\'s `ContractUnitCost` for that product. Per supplier: '
           'lines, units ordered and the amount paid above contract (units × difference). Return the ten largest.',
         sql='''SELECT s.SupplierName, COUNT(*) AS Lines, SUM(l.OrderedUnits) AS Units,
       SUM(l.OrderedUnits * (l.UnitCost - sp.ContractUnitCost)) AS AboveContract
FROM retail_supply_chain.PurchaseOrderLines l
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
JOIN retail_supply_chain.Suppliers s ON s.SupplierID = po.SupplierID
JOIN retail_supply_chain.SupplierProducts sp ON sp.SupplierID = po.SupplierID AND sp.ProductID = l.ProductID
GROUP BY s.SupplierName
ORDER BY AboveContract DESC, s.SupplierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         note='Every line is priced at the product\'s standard cost, never at the contract cost: 2,070.75 overpaid '
              'in total. A real finding for purchasing.',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Purchasing', title='Lines below the minimum order',
         q='List the PO lines that order fewer units than the supplier\'s `MinOrderUnits`: PO number, status, '
           'supplier, SKU, ordered and minimum.',
         sql='''SELECT po.PoNumber, po.PoStatus, s.SupplierName, p.SKU, l.OrderedUnits, sp.MinOrderUnits
FROM retail_supply_chain.PurchaseOrderLines l
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = l.PurchaseOrderID
JOIN retail_supply_chain.Suppliers s ON s.SupplierID = po.SupplierID
JOIN retail_supply_chain.Products p ON p.ProductID = l.ProductID
JOIN retail_supply_chain.SupplierProducts sp ON sp.SupplierID = po.SupplierID AND sp.ProductID = l.ProductID
WHERE l.OrderedUnits < sp.MinOrderUnits
ORDER BY po.PoNumber, p.SKU''',
         expect=lambda d: len(d) == 6),
    dict(level=I, sub='Dispatch', title='Dispatches by store region',
         q='Per store region: dispatches, units, value, stores reached and the warehouses that shipped.',
         sql='''SELECT s.Region, COUNT(*) AS Dispatches, SUM(m.MovedUnits) AS Units, SUM(m.MovementValue) AS Value,
       COUNT(DISTINCT d.StoreID) AS Stores, COUNT(DISTINCT m.WarehouseID) AS Warehouses
FROM retail_supply_chain.DispatchDestinations d
JOIN retail_supply_chain.StockMovements m ON m.MovementID = d.MovementID
JOIN retail_supply_chain.Stores s ON s.StoreID = d.StoreID
GROUP BY s.Region
ORDER BY Value DESC''',
         expect=lambda d: d['Dispatches'].sum() == 100),
    dict(level=I, sub='Production', title='How long production runs take',
         q='For Completed runs: per producing warehouse region, runs, the average days from `StartDate` to '
           '`CompletedDate` (one decimal), the shortest and the longest.',
         sql='''SELECT w.Region, COUNT(*) AS Runs, CAST(AVG(1.0 * DATEDIFF(day, po.StartDate, po.CompletedDate)) AS DECIMAL(4,1)) AS AvgDays,
       MIN(DATEDIFF(day, po.StartDate, po.CompletedDate)) AS Shortest, MAX(DATEDIFF(day, po.StartDate, po.CompletedDate)) AS Longest
FROM retail_supply_chain.ProductionOrders po
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = po.WarehouseID
WHERE po.ProductionStatus = 'Completed'
GROUP BY w.Region
ORDER BY AvgDays''',
         expect=lambda d: d['Runs'].sum() == 96),
    dict(level=I, sub='Quality', title='Defects per supplier',
         q='Per supplier with inspections: inspections, units sampled, defects and the defect rate in percent (two '
           'decimals). Return the ten worst.',
         sql='''SELECT s.SupplierName, COUNT(*) AS Inspections, SUM(q.SampleSize) AS Sampled, SUM(q.DefectsFound) AS Defects,
       CAST(100.0 * SUM(q.DefectsFound) / SUM(q.SampleSize) AS DECIMAL(5,2)) AS DefectPct
FROM retail_supply_chain.QualityInspections q
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = q.PurchaseOrderID
JOIN retail_supply_chain.Suppliers s ON s.SupplierID = po.SupplierID
GROUP BY s.SupplierName
ORDER BY DefectPct DESC, s.SupplierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Staff', title='Warehouse teams',
         q='Join `Employees` to itself: per Warehouse Manager, the warehouse, direct reports and the Active ones. '
           'Return the ten largest teams.',
         sql='''SELECT w.WarehouseName, CONCAT(m.FirstName, ' ', m.LastName) AS Manager, COUNT(e.EmployeeID) AS Reports,
       SUM(CASE WHEN e.EmploymentStatus = 'Active' THEN 1 ELSE 0 END) AS ActiveReports
FROM retail_supply_chain.Employees m
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = m.WarehouseID
LEFT JOIN retail_supply_chain.Employees e ON e.ManagerEmployeeID = m.EmployeeID
WHERE m.ManagerEmployeeID IS NULL
GROUP BY w.WarehouseName, m.FirstName, m.LastName
ORDER BY Reports DESC, w.WarehouseName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Status history', title='Hours in each status',
         q='Pivot the status history to one row per movement. Per category, for Closed movements: movements, average '
           'hours Pending → Open and Open → Closed (one decimal).',
         sql=f'''WITH h AS (
    SELECT MovementID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM retail_supply_chain.StockMovementStatusHistory
    GROUP BY MovementID
)
SELECT {CAT.format(c='m.MovementCategory')} AS Category, COUNT(*) AS Movements,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS PendingHours,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS OpenHours
FROM h
JOIN retail_supply_chain.StockMovements m ON m.MovementID = h.MovementID
WHERE h.ClosedAt IS NOT NULL
GROUP BY m.MovementCategory
ORDER BY Category''',
         expect=lambda d: d['Movements'].sum() == 204),
    dict(level=I, sub='Returns', title='Returns not yet booked',
         q='Returns (category C) only change stock when Closed. Per status: returns, units and value, and the '
           'warehouses waiting for them.',
         sql='''SELECT Status, COUNT(*) AS Returns, SUM(MovedUnits) AS Units, SUM(MovementValue) AS Value,
       COUNT(DISTINCT WarehouseID) AS Warehouses
FROM retail_supply_chain.StockMovements
WHERE MovementCategory = 'C'
GROUP BY Status
ORDER BY Returns DESC''',
         expect=lambda d: d['Returns'].sum() == 40),
    dict(level=I, sub='Counts', title='Count accuracy by who counted',
         q='Per job title of the counter: counts, counts with a difference, the accuracy in percent (one decimal) and '
           'the net variance.',
         sql='''SELECT e.JobTitle, COUNT(*) AS Counts,
       SUM(CASE WHEN c.CountedQuantity <> c.SystemQuantity THEN 1 ELSE 0 END) AS Differences,
       CAST(100.0 * SUM(CASE WHEN c.CountedQuantity = c.SystemQuantity THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS AccuracyPct,
       SUM(c.CountedQuantity - c.SystemQuantity) AS NetVariance
FROM retail_supply_chain.CycleCounts c
JOIN retail_supply_chain.Employees e ON e.EmployeeID = c.CountedByEmployeeID
GROUP BY e.JobTitle
ORDER BY AccuracyPct''',
         expect=lambda d: d['Counts'].sum() == 60),

    dict(level=I, sub='Quality', title='Who inspects the goods',
         q='Per job title of the inspector: inspections, defects found and the defect rate in percent (two decimals), '
           'and the inspections done by someone not working at the receiving warehouse.',
         sql='''SELECT e.JobTitle, COUNT(*) AS Inspections, SUM(q.DefectsFound) AS Defects,
       CAST(100.0 * SUM(q.DefectsFound) / SUM(q.SampleSize) AS DECIMAL(5,2)) AS DefectPct,
       SUM(CASE WHEN e.WarehouseID <> po.WarehouseID THEN 1 ELSE 0 END) AS OtherWarehouse
FROM retail_supply_chain.QualityInspections q
JOIN retail_supply_chain.Employees e ON e.EmployeeID = q.InspectorEmployeeID
JOIN retail_supply_chain.PurchaseOrders po ON po.PurchaseOrderID = q.PurchaseOrderID
GROUP BY e.JobTitle
ORDER BY Inspections DESC''',
         note='Pickers and forklift operators sign goods-in inspections too: no quality role exists in the data.',
         expect=lambda d: d['Inspections'].sum() == 50),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Audit', title='Completed runs with no stock receipt',
         q='Every Completed production run should have a receipt movement into its warehouse. Per completion month: '
           'Completed runs, runs with a receipt, runs without, and the planned units and cost of those without.',
         sql='''SELECT DATEFROMPARTS(YEAR(po.CompletedDate), MONTH(po.CompletedDate), 1) AS Month, COUNT(*) AS Completed,
       SUM(CASE WHEN m.MovementID IS NOT NULL THEN 1 ELSE 0 END) AS Received,
       SUM(CASE WHEN m.MovementID IS NULL THEN 1 ELSE 0 END) AS NotReceived,
       SUM(CASE WHEN m.MovementID IS NULL THEN po.PlannedUnits ELSE 0 END) AS UnitsMissing,
       SUM(CASE WHEN m.MovementID IS NULL THEN po.PlannedCost ELSE 0 END) AS CostMissing
FROM retail_supply_chain.ProductionOrders po
LEFT JOIN retail_supply_chain.StockMovements m ON m.ProductionOrderID = po.ProductionOrderID
WHERE po.ProductionStatus = 'Completed'
GROUP BY DATEFROMPARTS(YEAR(po.CompletedDate), MONTH(po.CompletedDate), 1)
ORDER BY Month''',
         note='A real finding: 46 of the 96 Completed runs never reached stock. In this training data receipts stop '
              'after May, so the later runs have nowhere to go; in a real plant this is goods lost between the line '
              'and the shelf.',
         expect=lambda d: d['NotReceived'].sum() == 46),
    dict(level=A, sub='Purchasing', title='Buying from the cheapest approved supplier',
         q='For every PO line, rank the approved suppliers of the product by `ContractUnitCost` with `ROW_NUMBER` and '
           'find the cheapest. Per PO status: lines, lines placed with the cheapest supplier, and the extra cost of '
           'the others at contract prices (units × (their contract − cheapest contract)).',
         sql='''WITH c AS (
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
ORDER BY Lines DESC''',
         expect=lambda d: d['Lines'].sum() == 106),
    dict(level=A, sub='Trends', title='Net stock flow by month',
         q='Per month: units in and out of Closed movements, the net, and the running stock change with `SUM() OVER`.',
         sql='''WITH m AS (
    SELECT DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1) AS Month,
           SUM(CASE WHEN Direction = 'IN' THEN MovedUnits ELSE 0 END) AS UnitsIn,
           SUM(CASE WHEN Direction = 'OUT' THEN MovedUnits ELSE 0 END) AS UnitsOut
    FROM retail_supply_chain.StockMovements
    WHERE Status = 'Closed'
    GROUP BY DATEFROMPARTS(YEAR(MovementDate), MONTH(MovementDate), 1)
)
SELECT Month, UnitsIn, UnitsOut, UnitsIn - UnitsOut AS Net, SUM(UnitsIn - UnitsOut) OVER (ORDER BY Month) AS RunningChange
FROM m
ORDER BY Month'''),
    dict(level=A, sub='Stores', title='Days between deliveries to a store',
         q='Use `LAG` over the dispatches of each store (through `DispatchDestinations`) for the days between '
           'consecutive deliveries. Per store region: stores with a repeat delivery, the average gap (one decimal), '
           'shortest and longest.',
         sql='''WITH g AS (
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
ORDER BY AvgGap''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Stock', title='Months of cover',
         q='Per product: units on hand (all warehouses), units dispatched in the five dispatch months (June to '
           'October) and the months of cover (on hand / monthly dispatch, one decimal). Return the ten products with '
           'the least cover.',
         sql='''WITH oh AS (SELECT ProductID, SUM(QuantityOnHand) AS OnHand FROM retail_supply_chain.StockBalances GROUP BY ProductID),
d AS (SELECT ProductID, SUM(MovedUnits) AS Dispatched FROM retail_supply_chain.StockMovements
      WHERE MovementCategory = 'B' AND Status = 'Closed' GROUP BY ProductID)
SELECT p.SKU, p.ProductName, p.Sourcing, oh.OnHand, d.Dispatched,
       CAST(oh.OnHand / (d.Dispatched / 5.0) AS DECIMAL(6,1)) AS MonthsOfCover
FROM retail_supply_chain.Products p
JOIN oh ON oh.ProductID = p.ProductID
JOIN d ON d.ProductID = p.ProductID
ORDER BY MonthsOfCover, p.SKU
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Production', title='Materials needed for open production',
         q='For Planned and InProgress runs, the materials still needed: recipe quantity × planned units minus what '
           'has been used so far. Per material: runs, quantity still needed and its cost. Return the ten most '
           'expensive.',
         sql='''WITH u AS (SELECT ProductionOrderID, MaterialID, SUM(QuantityUsed) AS Used FROM retail_supply_chain.MaterialUsage GROUP BY ProductionOrderID, MaterialID)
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Quality', title='Do late deliveries have more defects?',
         q='Mark each received PO as on time or late (its latest receipt after `ExpectedDate`) and compare the '
           'inspections: POs, units sampled, defects and the defect rate in percent (two decimals). Aggregate the '
           'receipts per PO first.',
         sql='''WITH r AS (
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
ORDER BY Delivery''',
         expect=lambda d: d['POs'].sum() == 50),
    dict(level=A, sub='Pivot', title='Movement value by region and category',
         q='Pivot the Closed movement value by warehouse region (rows) and category (columns Receipt, Dispatch, '
           'Return), with the dispatch share of receipts in percent (one decimal).',
         sql='''SELECT w.Region,
       SUM(CASE WHEN m.MovementCategory = 'A' THEN m.MovementValue ELSE 0 END) AS Receipts,
       SUM(CASE WHEN m.MovementCategory = 'B' THEN m.MovementValue ELSE 0 END) AS Dispatches,
       SUM(CASE WHEN m.MovementCategory = 'C' THEN m.MovementValue ELSE 0 END) AS Returns,
       CAST(100.0 * SUM(CASE WHEN m.MovementCategory = 'B' THEN m.MovementValue ELSE 0 END)
            / SUM(CASE WHEN m.MovementCategory = 'A' THEN m.MovementValue ELSE 0 END) AS DECIMAL(5,1)) AS DispatchPct
FROM retail_supply_chain.StockMovements m
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = m.WarehouseID
WHERE m.Status = 'Closed'
GROUP BY w.Region
ORDER BY Receipts DESC''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Stock', title='ABC analysis of dispatched value',
         q='Rank the products by Closed dispatch value. With a running `SUM() OVER` share of the total, class them '
           '`A` (running share up to 80%), `B` (up to 95%) and `C` (the rest). Per class: products, value and share '
           'in percent (one decimal).',
         sql='''WITH v AS (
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
ORDER BY Class''',
         expect=lambda d: len(d) == 3),
    dict(level=A, sub='Counts', title='Shrinkage by warehouse',
         q='Value the cycle count variances at the product `UnitCost`. Per warehouse with a difference: counts, the '
           'net units and the net value (negative = missing stock). Return them from the largest loss.',
         sql='''SELECT w.WarehouseName, COUNT(*) AS Counts, SUM(c.CountedQuantity - c.SystemQuantity) AS NetUnits,
       SUM((c.CountedQuantity - c.SystemQuantity) * p.UnitCost) AS NetValue
FROM retail_supply_chain.CycleCounts c
JOIN retail_supply_chain.Warehouses w ON w.WarehouseID = c.WarehouseID
JOIN retail_supply_chain.Products p ON p.ProductID = c.ProductID
WHERE c.CountedQuantity <> c.SystemQuantity
GROUP BY w.WarehouseName
ORDER BY NetValue, w.WarehouseName''',
         expect=lambda d: len(d) > 0),
    dict(level=A, sub='Stock', title='Below reorder with nothing on order',
         q='For balances below their reorder level, check whether supply is on the way: units on Confirmed PO lines '
           'into that warehouse (Bought) or Planned / InProgress runs for that warehouse (Made). Per sourcing: '
           'balances below reorder, those with open supply and those with none. Aggregate the open supply per '
           'warehouse and product first.',
         sql='''WITH s AS (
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
ORDER BY p.Sourcing''',
         expect=lambda d: d['BelowReorder'].sum() == 40),
    dict(level=A, sub='Calendar', title='Receipts week by week',
         q='Build the 22 weeks from Monday 1 January to Sunday 2 June 2024 with a recursive CTE, count the Closed '
           'receipts and units per week (a receipt belongs to the week whose Monday is on or before it: a half-open '
           'range), and add the running units with `SUM() OVER`. Weeks without a receipt must still appear.',
         sql='''WITH weeks AS (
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
ORDER BY w.WeekNo''',
         expect=lambda d: len(d) == 22),
    dict(level=A, sub='Production', title='Efficiency by producing warehouse',
         q='For Completed runs, compare the actual material cost (used quantity × material cost) with `PlannedCost`. '
           'Per warehouse: runs, planned cost, actual cost and the overrun in percent (two decimals). Return the five '
           'largest overruns.',
         sql='''WITH u AS (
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
OFFSET 0 ROWS FETCH NEXT 5 ROWS ONLY''',
         expect=lambda d: len(d) == 5),

    dict(level=A, sub='Returns', title='Returns against dispatches',
         q='Per Bought product with returns: units dispatched (Closed), units returned (all statuses) and returned '
           'units as a percent of dispatched (one decimal, NULL when never dispatched). Aggregate each side first and '
           'return the ten highest.',
         sql='''WITH d AS (SELECT ProductID, SUM(MovedUnits) AS Dispatched FROM retail_supply_chain.StockMovements
           WHERE MovementCategory = 'B' AND Status = 'Closed' GROUP BY ProductID),
r AS (SELECT ProductID, SUM(MovedUnits) AS Returned FROM retail_supply_chain.StockMovements
      WHERE MovementCategory = 'C' GROUP BY ProductID)
SELECT p.SKU, p.ProductName, COALESCE(d.Dispatched, 0) AS Dispatched, r.Returned,
       CAST(100.0 * r.Returned / NULLIF(d.Dispatched, 0) AS DECIMAL(7,1)) AS ReturnPct
FROM r
JOIN retail_supply_chain.Products p ON p.ProductID = r.ProductID
LEFT JOIN d ON d.ProductID = r.ProductID
ORDER BY ReturnPct DESC, p.SKU
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         note='Returned units far above dispatched ones mean the returns come from stock shipped before 2024 (or '
              'through another channel): the movements alone cannot explain them.',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Stock', title='Stock turnover by warehouse',
         q='Turnover = Closed dispatch value / average stock value, where the average is (opening value + closing '
           'value) / 2 at unit cost. Per warehouse with dispatches: dispatch value, average stock value and turnover '
           '(three decimals). Return the five slowest and the five fastest with `UNION ALL`.',
         sql='''WITH v AS (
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
ORDER BY Grp DESC, Turnover''',
         expect=lambda d: len(d) == 10),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='A movement fact view',
         q='''Create the view `retail_supply_chain.vw_MovementFacts` with **one row per stock movement**: `MovementID`,
`MovementReference`, `MovementDate`, `Category`, `Direction`, `Status`, `Warehouse`, `Region`, `SKU`, `Sourcing`,
`Supplier`, `Units`, `Value`, `SignedUnits` (+ IN, − OUT, 0 unless Closed), `PoNumber` (NULL unless it received a PO
line), `ProductionReference` (NULL unless a production receipt), `Store` (NULL unless a dispatch) and `DaysLate`
(receipt date − PO expected date, NULL when not a PO receipt). Then query it: per `Category`, movements, units, value,
signed units, PO receipts, production receipts and the average days late (two decimals).

Acceptance checks: the view has 240 rows and its `SUM(SignedUnits)` equals Σ `QuantityOnHand` − Σ `OpeningQuantity`;
the query returns {rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW retail_supply_chain.vw_MovementFacts AS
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
LEFT JOIN retail_supply_chain.Stores st ON st.StoreID = d.StoreID''',
              '''SELECT Category, COUNT(*) AS Movements, SUM(Units) AS Units, SUM(Value) AS Value, SUM(SignedUnits) AS SignedUnits,
       COUNT(PoNumber) AS PoReceipts, COUNT(ProductionReference) AS ProductionReceipts,
       CAST(AVG(1.0 * DaysLate) AS DECIMAL(5,2)) AS AvgDaysLate
FROM retail_supply_chain.vw_MovementFacts
GROUP BY Category
ORDER BY Value DESC'''],
         expect=lambda d: d['Movements'].sum() == 240),
    dict(level=E, sub='Suppliers', title='A supplier scorecard',
         q='''One row per outside supplier with a received PO: `SupplierName`, `LeadTimeDays`, `POs`, `Lines`,
`UnitsReceived`, `OnTimePct` (lines received on or before `ExpectedDate`, one decimal), `AvgDaysLate` (of late
lines, one decimal, NULL when none), `DefectPct` (inspections, two decimals), `AboveContract` (units × (paid −
contract)) and `ApprovedProducts`. Score = `OnTimePct` − 2 × `DefectPct` − `AboveContract` / 10; return the ten
lowest scores. Aggregate each source separately.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH l AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=E, sub='Warehouses', title='Warehouse 360',
         q='''Create the view `retail_supply_chain.vw_Warehouse360` with **one row per warehouse** (all 50):
`WarehouseName`, `Region`, `Products`, `OnHand`, `StockValue` (at unit cost), `BelowReorder`, `ReceiptsIn`,
`DispatchesOut`, `ReturnsPending` (Open or Pending returns), `Counts`, `CountDifferences`, `ShrinkValue` (net count
variance at unit cost), `ActiveStaff`, `RunsCompleted` and a `Flag`: `Count review` when it has 2 or more count
differences, else `Restock` when 2 or more balances are below reorder, else `OK`. Then query it: per `Flag` and
`Region`, warehouses, stock value and shrink value.

Acceptance checks: the view has 50 rows and its `SUM(OnHand)` equals the `StockBalances` total; the query returns
{rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW retail_supply_chain.vw_Warehouse360 AS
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
LEFT JOIN r ON r.WarehouseID = w.WarehouseID''',
              '''SELECT Flag, Region, COUNT(*) AS Warehouses, SUM(StockValue) AS StockValue, SUM(ShrinkValue) AS ShrinkValue
FROM retail_supply_chain.vw_Warehouse360
GROUP BY Flag, Region
ORDER BY CASE Flag WHEN 'Count review' THEN 1 WHEN 'Restock' THEN 2 ELSE 3 END, Region'''],
         expect=lambda d: d['Warehouses'].sum() == 50),
    dict(level=E, sub='Products', title='Product cost and availability',
         q='''One row per product (all 100): `SKU`, `ProductName`, `Sourcing`, `UnitCost`, `SourceCost` (recipe
material cost for Made products, the cheapest contract cost for Bought ones), `CostGapPct` ((unit cost − source cost)
/ unit cost, one decimal), `OnHand`, `Dispatched` (Closed dispatches), `MonthsOfCover` (on hand / (dispatched / 5),
one decimal, NULL when nothing dispatched), `OpenSupply` (units on Confirmed PO lines for Bought products, planned
units of Planned or InProgress runs for Made ones) and a `Flag`: `Reorder now` when cover is under 18 months and
no open supply, else `Watch` when cover is under 24 months, else `OK`. Return the flagged products, Reorder now first,
then by cover.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql=f'''WITH r AS (
    {RECIPE}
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
ORDER BY CASE Flag WHEN 'Reorder now' THEN 1 ELSE 2 END, MonthsOfCover, SKU''',
         expect=lambda d: len(d) > 0),
    dict(level=E, sub='Inventory value', title='Monthly inventory value bridge',
         q='''Finance wants the stock value at standard cost month by month: start from the opening value (Σ
`OpeningQuantity` × `UnitCost`), then per month add the Closed receipts and returns, subtract the Closed dispatches,
and carry the closing value forward with `SUM() OVER`. Return per month `Receipts`, `Returns`, `Dispatches`, `Net`
and `ClosingValue`.

Acceptance checks: {rows} rows; the first is {first}. The last closing value equals Σ `QuantityOnHand` × `UnitCost`.''',
         sql='''WITH o AS (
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
ORDER BY m.Month'''),
]
