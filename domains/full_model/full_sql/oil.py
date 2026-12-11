"""Permian Ridge Energy: SQL questions on the full source system (all 18 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'Permian Ridge Energy'
INTRO = ('These questions use the whole Permian Ridge source system, not only the five course tables: site details '
         'and storage capacity, the carrier fleet and drivers with the vehicle and driver of every shipment, product '
         'specs and quarterly list prices, where each shipment was delivered, customer invoices and the payments '
         'received, the inventory snapshot of 1 January 2025, safety incidents and the shipment status history. '
         'They are the questions a lubricants distributor answers every week: shipment values that must reconcile, '
         'price realization against list, fleet use, receivables and credit exposure, stock cover and site safety. '
         'Read the [full data dictionary](../../lakehouse/README.md) first. Rules the answers rely on: '
         '`ShipmentType` A = contract delivery, B = spot delivery, C = terminal transfer (to another site, not a '
         'customer); `ShipmentValue` is the sum of its lines and `UnitCount` the sum of quantities (containers); '
         'only Closed shipments are delivered; each shipment gets the smallest vehicle of its carrier that can hold '
         'the containers; invoices are raised on delivery for customer shipments with `DueDate` = `InvoiceDate` + '
         'the customer\'s `PaymentTermsDays`.')

TYPE = "CASE {c} WHEN 'A' THEN 'Contract' WHEN 'B' THEN 'Spot' ELSE 'Transfer' END"

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Sites', title='Sites by region and type',
         q='Join `Sites` to `SiteDetails`: per `Region` and `SiteType`, the number of sites and their total '
           '`StorageCapacityContainers`. Order by region and type.',
         sql='''SELECT s.Region, d.SiteType, COUNT(*) AS Sites, SUM(d.StorageCapacityContainers) AS Capacity
FROM oil.Sites s
JOIN oil.SiteDetails d ON d.SiteID = s.SiteID
GROUP BY s.Region, d.SiteType
ORDER BY s.Region, d.SiteType''',
         expect=lambda d: len(d) == 8),
    dict(level=B, sub='Fleet', title='The vehicle fleet',
         q='Per `VehicleType`: vehicles, capacity in containers, and the oldest, newest and average `ModelYear` '
           '(one decimal).',
         sql='''SELECT VehicleType, COUNT(*) AS Vehicles, MAX(CapacityContainers) AS Capacity,
       MIN(ModelYear) AS Oldest, MAX(ModelYear) AS Newest, CAST(AVG(1.0 * ModelYear) AS DECIMAL(6,1)) AS AvgYear
FROM oil.Vehicles
GROUP BY VehicleType
ORDER BY Capacity''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Fleet', title='Drivers by licence',
         q='Count the drivers per `LicenseClass` and `HazmatEndorsed`, with the earliest and latest `HireDate`.',
         sql='''SELECT LicenseClass, HazmatEndorsed, COUNT(*) AS Drivers, MIN(HireDate) AS FirstHire, MAX(HireDate) AS LastHire
FROM oil.Drivers
GROUP BY LicenseClass, HazmatEndorsed
ORDER BY LicenseClass, HazmatEndorsed''',
         expect=lambda d: len(d) == 4),
    dict(level=B, sub='Products', title='Product lines',
         q='From `ProductSpecs`: per `ProductLine`, the number of products, the number of grades and the smallest and '
           'largest `PackSizeLitres`.',
         sql='''SELECT ProductLine, COUNT(*) AS Products, COUNT(DISTINCT Grade) AS Grades,
       MIN(PackSizeLitres) AS SmallestPack, MAX(PackSizeLitres) AS LargestPack
FROM oil.ProductSpecs
GROUP BY ProductLine
ORDER BY ProductLine''',
         expect=lambda d: len(d) == 6),
    dict(level=B, sub='Shipments', title='Shipments by status and type',
         q='Count the shipments and total `ShipmentValue` per `Status` and type, with the type shown as Contract (A), '
           'Spot (B) or Transfer (C).',
         sql=f'''SELECT Status, {TYPE.format(c='ShipmentType')} AS Type, COUNT(*) AS Shipments, SUM(ShipmentValue) AS Value
FROM oil.Shipments
GROUP BY Status, ShipmentType
ORDER BY Status, ShipmentType''',
         expect=lambda d: len(d) == 9),
    dict(level=B, sub='Customers', title='Customers by industry',
         q='Per `Industry`: customers, total `CreditLimit` and the average `PaymentTermsDays` (one decimal). Largest '
           'credit first.',
         sql='''SELECT Industry, COUNT(*) AS Customers, SUM(CreditLimit) AS CreditLimit,
       CAST(AVG(1.0 * PaymentTermsDays) AS DECIMAL(5,1)) AS AvgTerms
FROM oil.Customers
GROUP BY Industry
ORDER BY CreditLimit DESC''',
         expect=lambda d: len(d) == 5),
    dict(level=B, sub='Invoices', title='Invoices by status',
         q='Count the invoices and total `InvoiceAmount` per `InvoiceStatus`.',
         sql='''SELECT InvoiceStatus, COUNT(*) AS Invoices, SUM(InvoiceAmount) AS Amount
FROM oil.Invoices
GROUP BY InvoiceStatus
ORDER BY Amount DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Payments', title='Payments by method',
         q='Per `PaymentMethod` in `InvoicePayments`: payments, amount and the largest single payment.',
         sql='''SELECT PaymentMethod, COUNT(*) AS Payments, SUM(Amount) AS Amount, MAX(Amount) AS Largest
FROM oil.InvoicePayments
GROUP BY PaymentMethod
ORDER BY Amount DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Safety', title='Incidents by category and severity',
         q='Per `Category` and `Severity` in `SafetyIncidents`: incidents and lost work days. Order by category and '
           'severity.',
         sql='''SELECT Category, Severity, COUNT(*) AS Incidents, SUM(LostWorkDays) AS LostDays
FROM oil.SafetyIncidents
GROUP BY Category, Severity
ORDER BY Category, Severity'''),
    dict(level=B, sub='Prices', title='A product\'s list price through the year',
         q='Show the quarterly list prices of the product `LUBE-00003` from `ProductPriceHistory`, with the product '
           'name, oldest first, and its current `PricePerUnit` from `Products` on every row.',
         sql='''SELECT p.ProductName, h.EffectiveDate, h.ListPricePerUnit, p.PricePerUnit AS CurrentPrice
FROM oil.ProductPriceHistory h
JOIN oil.Products p ON p.ProductID = h.ProductID
WHERE p.ProductCode = 'LUBE-00003'
ORDER BY h.EffectiveDate''',
         expect=lambda d: len(d) == 4),
    dict(level=B, sub='Inventory', title='Containers on hand per site',
         q='From the `SiteInventory` snapshot: the ten sites with the most containers on hand, with the number of '
           'products stocked.',
         sql='''SELECT s.SiteName, COUNT(*) AS Products, SUM(i.QuantityContainers) AS Containers
FROM oil.SiteInventory i
JOIN oil.Sites s ON s.SiteID = i.SiteID
GROUP BY s.SiteName
ORDER BY Containers DESC, s.SiteName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=B, sub='Shipments', title='Monthly shipments',
         q='Per month of `ShipDate`: shipments, containers (`UnitCount`) and value. Show the month as its first day.',
         sql='''SELECT DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1) AS Month, COUNT(*) AS Shipments,
       SUM(UnitCount) AS Containers, SUM(ShipmentValue) AS Value
FROM oil.Shipments
GROUP BY DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1)
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=B, sub='Deliveries', title='Delivery condition',
         q='Count the rows of `ShipmentDeliveries` per `DeliveryCondition` (show NULL as `Not delivered`), with how '
           'many go to a customer and how many to another site.',
         sql='''SELECT ISNULL(DeliveryCondition, 'Not delivered') AS Condition, COUNT(*) AS Deliveries,
       COUNT(CustomerID) AS ToCustomer, COUNT(DestinationSiteID) AS ToSite
FROM oil.ShipmentDeliveries
GROUP BY DeliveryCondition
ORDER BY Deliveries DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Workflow', title='Status transitions',
         q='Count the rows of `ShipmentStatusHistory` per `FromStatus` → `ToStatus`, with NULL shown as `(new)`.',
         sql='''SELECT ISNULL(FromStatus, '(new)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM oil.ShipmentStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Carriers', title='Inactive carriers',
         q='List the carriers whose `Active` flag is off, with their code and the number of vehicles and drivers '
           'they still have on file.',
         sql='''SELECT c.CarrierCode, c.CarrierName,
       (SELECT COUNT(*) FROM oil.Vehicles v WHERE v.CarrierID = c.CarrierID) AS Vehicles,
       (SELECT COUNT(*) FROM oil.Drivers d WHERE d.CarrierID = c.CarrierID) AS Drivers
FROM oil.Carriers c
WHERE c.Active = 0
ORDER BY c.CarrierCode''',
         expect=lambda d: len(d) == 3),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Data quality', title='Headers agree with their lines',
         q='`ShipmentValue` must equal the sum of `Quantity * PricePerUnit` of the shipment\'s lines and `UnitCount` '
           'the sum of `Quantity`. Return the shipments checked and the number that break each rule.',
         sql='''WITH l AS (
    SELECT ShipmentID, SUM(Quantity * PricePerUnit) AS LineValue, SUM(Quantity) AS Units
    FROM oil.ShipmentItems GROUP BY ShipmentID
)
SELECT COUNT(*) AS Shipments,
       SUM(CASE WHEN s.ShipmentValue <> l.LineValue THEN 1 ELSE 0 END) AS ValueMismatches,
       SUM(CASE WHEN s.UnitCount <> l.Units THEN 1 ELSE 0 END) AS UnitMismatches
FROM oil.Shipments s
JOIN l ON l.ShipmentID = s.ShipmentID''',
         expect=lambda d: d.iloc[0, 1] == 0 and d.iloc[0, 2] == 0),
    dict(level=I, sub='Products', title='Volume shipped in litres',
         q='Containers come in pack sizes. Per `ProductLine`: containers shipped, litres shipped (`Quantity * '
           'PackSizeLitres`) and value, on all shipments. Most litres first.',
         sql='''SELECT ps.ProductLine, SUM(i.Quantity) AS Containers, SUM(i.Quantity * ps.PackSizeLitres) AS Litres,
       SUM(i.Quantity * i.PricePerUnit) AS Value
FROM oil.ShipmentItems i
JOIN oil.ProductSpecs ps ON ps.ProductID = i.ProductID
GROUP BY ps.ProductLine
ORDER BY Litres DESC''',
         expect=lambda d: len(d) == 6),
    dict(level=I, sub='Carriers', title='Carriers without shipments',
         q='Use `NOT EXISTS` to list the carriers that carried no shipment in 2024, with their `Active` flag.',
         sql='''SELECT c.CarrierCode, c.CarrierName, c.Active
FROM oil.Carriers c
WHERE NOT EXISTS (SELECT 1 FROM oil.Shipments s WHERE s.CarrierID = c.CarrierID)
ORDER BY c.CarrierCode''',
         note='They are exactly the three inactive carriers.',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Deliveries', title='Where shipments go',
         q='Join `Shipments` to `ShipmentDeliveries`. Per shipment type: deliveries to a customer, deliveries to '
           'another site, and how many break the rule (transfers must go to a site, contract and spot to a customer).',
         sql=f'''SELECT {TYPE.format(c='s.ShipmentType')} AS Type, COUNT(d.CustomerID) AS ToCustomer,
       COUNT(d.DestinationSiteID) AS ToSite,
       SUM(CASE WHEN (s.ShipmentType = 'C' AND d.CustomerID IS NOT NULL)
                  OR (s.ShipmentType <> 'C' AND d.DestinationSiteID IS NOT NULL) THEN 1 ELSE 0 END) AS RuleBreaks
FROM oil.Shipments s
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = s.ShipmentID
GROUP BY s.ShipmentType
ORDER BY s.ShipmentType''',
         expect=lambda d: d['RuleBreaks'].sum() == 0),
    dict(level=I, sub='Deliveries', title='Transit time',
         q='For delivered shipments: per type, the average, shortest and longest hours from `DispatchedAt` to '
           '`DeliveredAt` (average with one decimal).',
         sql=f'''SELECT {TYPE.format(c='s.ShipmentType')} AS Type, COUNT(*) AS Delivered,
       CAST(AVG(DATEDIFF(minute, s.DispatchedAt, d.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS AvgHours,
       MIN(DATEDIFF(hour, s.DispatchedAt, d.DeliveredAt)) AS MinHours,
       MAX(DATEDIFF(hour, s.DispatchedAt, d.DeliveredAt)) AS MaxHours
FROM oil.Shipments s
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = s.ShipmentID
WHERE d.DeliveredAt IS NOT NULL
GROUP BY s.ShipmentType
ORDER BY s.ShipmentType''',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Customers', title='Top customers by invoiced value',
         q='The ten customers with the highest invoiced amount, with `Industry`, `CreditLimit`, invoices and amount.',
         sql='''SELECT c.CustomerName, c.Industry, c.CreditLimit, COUNT(*) AS Invoices, SUM(i.InvoiceAmount) AS Invoiced
FROM oil.Invoices i
JOIN oil.Customers c ON c.CustomerID = i.CustomerID
GROUP BY c.CustomerName, c.Industry, c.CreditLimit
ORDER BY Invoiced DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Receivables', title='Paid and open per invoice status',
         q='Per `InvoiceStatus`: invoices, amount invoiced, amount paid (from `InvoicePayments`) and the open balance. '
           'Aggregate the payments per invoice first.',
         sql='''WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID)
SELECT i.InvoiceStatus, COUNT(*) AS Invoices, SUM(i.InvoiceAmount) AS Invoiced, ISNULL(SUM(p.Paid), 0) AS Paid,
       SUM(i.InvoiceAmount) - ISNULL(SUM(p.Paid), 0) AS OpenBalance
FROM oil.Invoices i
LEFT JOIN p ON p.InvoiceID = i.InvoiceID
GROUP BY i.InvoiceStatus
ORDER BY OpenBalance DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Fleet', title='Vehicle fill rate',
         q='Join `ShipmentAssignments` to `Vehicles` and `Shipments`. Per `VehicleType`: shipments, average '
           'containers and the average fill rate (`UnitCount / CapacityContainers`) in percent (one decimal).',
         sql='''SELECT v.VehicleType, COUNT(*) AS Shipments, CAST(AVG(1.0 * s.UnitCount) AS DECIMAL(6,1)) AS AvgContainers,
       CAST(AVG(100.0 * s.UnitCount / v.CapacityContainers) AS DECIMAL(5,1)) AS FillPct
FROM oil.ShipmentAssignments a
JOIN oil.Vehicles v ON v.VehicleID = a.VehicleID
JOIN oil.Shipments s ON s.ShipmentID = a.ShipmentID
GROUP BY v.VehicleType
ORDER BY v.VehicleType''',
         note='No shipment needed a tractor-trailer: the largest one has 118 containers.'),
    dict(level=I, sub='Fleet', title='Busiest drivers',
         q='The ten drivers with the most shipments: full name (`CONCAT`), carrier, licence class and shipments.',
         sql='''SELECT CONCAT(d.FirstName, ' ', d.LastName) AS Driver, c.CarrierName, d.LicenseClass, COUNT(*) AS Shipments
FROM oil.ShipmentAssignments a
JOIN oil.Drivers d ON d.DriverID = a.DriverID
JOIN oil.Carriers c ON c.CarrierID = d.CarrierID
GROUP BY d.DriverID, d.FirstName, d.LastName, c.CarrierName, d.LicenseClass
ORDER BY Shipments DESC, Driver
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Safety', title='Incidents per site type',
         q='Per `SiteType`: sites, sites with at least one incident, incidents, lost work days and incidents per '
           'site (two decimals). Start from `SiteDetails` so sites without incidents count.',
         sql='''SELECT d.SiteType, COUNT(DISTINCT d.SiteID) AS Sites, COUNT(DISTINCT i.SiteID) AS SitesWithIncidents,
       COUNT(i.IncidentID) AS Incidents, ISNULL(SUM(i.LostWorkDays), 0) AS LostDays,
       CAST(1.0 * COUNT(i.IncidentID) / COUNT(DISTINCT d.SiteID) AS DECIMAL(5,2)) AS PerSite
FROM oil.SiteDetails d
LEFT JOIN oil.SafetyIncidents i ON i.SiteID = d.SiteID
GROUP BY d.SiteType
ORDER BY d.SiteType''',
         expect=lambda d: len(d) == 2),
    dict(level=I, sub='Deliveries', title='Damage by carrier',
         q='Per carrier with at least one delivered shipment: deliveries, deliveries with `Minor damage` and the '
           'damage rate in percent (one decimal). Only carriers with damage, highest rate first.',
         sql='''SELECT c.CarrierName, COUNT(*) AS Delivered,
       SUM(CASE WHEN d.DeliveryCondition = 'Minor damage' THEN 1 ELSE 0 END) AS Damaged,
       CAST(100.0 * SUM(CASE WHEN d.DeliveryCondition = 'Minor damage' THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS DamagePct
FROM oil.ShipmentDeliveries d
JOIN oil.Shipments s ON s.ShipmentID = d.ShipmentID
JOIN oil.Carriers c ON c.CarrierID = s.CarrierID
WHERE d.DeliveredAt IS NOT NULL
GROUP BY c.CarrierName
HAVING SUM(CASE WHEN d.DeliveryCondition = 'Minor damage' THEN 1 ELSE 0 END) > 0
ORDER BY DamagePct DESC, c.CarrierName'''),
    dict(level=I, sub='Network', title='Terminal transfer flows',
         q='Terminal transfers move stock between sites. Count them per origin region → destination region (join '
           '`Sites` twice) with the containers moved.',
         sql='''SELECT o.Region AS FromRegion, dst.Region AS ToRegion, COUNT(*) AS Transfers, SUM(s.UnitCount) AS Containers
FROM oil.Shipments s
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = s.ShipmentID
JOIN oil.Sites o ON o.SiteID = s.SiteID
JOIN oil.Sites dst ON dst.SiteID = d.DestinationSiteID
WHERE s.ShipmentType = 'C'
GROUP BY o.Region, dst.Region
ORDER BY Transfers DESC, FromRegion, ToRegion'''),
    dict(level=I, sub='Prices', title='List price change through the year',
         q='Per `ProductLine`: the average list price on 2024-01-01 and on 2024-10-01 and the change in percent (one '
           'decimal). Use conditional aggregation on `ProductPriceHistory`.',
         sql='''SELECT ps.ProductLine,
       CAST(AVG(CASE WHEN h.EffectiveDate = '2024-01-01' THEN h.ListPricePerUnit END) AS DECIMAL(12,2)) AS JanPrice,
       CAST(AVG(CASE WHEN h.EffectiveDate = '2024-10-01' THEN h.ListPricePerUnit END) AS DECIMAL(12,2)) AS OctPrice,
       CAST(100.0 * (AVG(CASE WHEN h.EffectiveDate = '2024-10-01' THEN h.ListPricePerUnit END)
                     - AVG(CASE WHEN h.EffectiveDate = '2024-01-01' THEN h.ListPricePerUnit END))
            / AVG(CASE WHEN h.EffectiveDate = '2024-01-01' THEN h.ListPricePerUnit END) AS DECIMAL(5,1)) AS ChangePct
FROM oil.ProductPriceHistory h
JOIN oil.ProductSpecs ps ON ps.ProductID = h.ProductID
GROUP BY ps.ProductLine
ORDER BY ps.ProductLine''',
         expect=lambda d: len(d) == 6),
    dict(level=I, sub='Inventory', title='Sites over capacity',
         q='Compare the containers on hand (`SiteInventory`) with `StorageCapacityContainers`. List the sites holding '
           'more than their capacity, with the fill in percent (one decimal), fullest first.',
         sql='''WITH inv AS (SELECT SiteID, SUM(QuantityContainers) AS OnHand FROM oil.SiteInventory GROUP BY SiteID)
SELECT s.SiteName, d.SiteType, inv.OnHand, d.StorageCapacityContainers AS Capacity,
       CAST(100.0 * inv.OnHand / d.StorageCapacityContainers AS DECIMAL(6,1)) AS FillPct
FROM inv
JOIN oil.Sites s ON s.SiteID = inv.SiteID
JOIN oil.SiteDetails d ON d.SiteID = inv.SiteID
WHERE inv.OnHand > d.StorageCapacityContainers
ORDER BY FillPct DESC''',
         expect=lambda d: len(d) == 17),
    dict(level=I, sub='Workflow', title='Shipments still in progress',
         q='List the Open shipments with their site, carrier, type, value and the days since dispatch as of '
           '2025-01-01, oldest first.',
         sql=f'''SELECT s.ShipmentReference, st.SiteName, c.CarrierName, {TYPE.format(c='s.ShipmentType')} AS Type,
       s.ShipmentValue, DATEDIFF(day, s.DispatchedAt, '2025-01-01') AS DaysOpen
FROM oil.Shipments s
JOIN oil.Sites st ON st.SiteID = s.SiteID
JOIN oil.Carriers c ON c.CarrierID = s.CarrierID
WHERE s.Status = 'Open'
ORDER BY DaysOpen DESC, s.ShipmentReference''',
         expect=lambda d: len(d) == 24),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Prices', title='Price realization against list (as-of join)',
         q='Each line should be priced near the list price **in effect on the ship date**. Turn '
           '`ProductPriceHistory` into ranges with `LEAD(EffectiveDate)` and join every line to the price whose range '
           'contains `ShipDate`. Per `ProductLine`: lines, lines at, below and above list, and the average deviation '
           'from list in percent (two decimals).',
         sql='''WITH ph AS (
    SELECT ProductID, EffectiveDate, ListPricePerUnit,
           LEAD(EffectiveDate) OVER (PARTITION BY ProductID ORDER BY EffectiveDate) AS NextDate
    FROM oil.ProductPriceHistory
)
SELECT ps.ProductLine, COUNT(*) AS Lines,
       SUM(CASE WHEN i.PricePerUnit = ph.ListPricePerUnit THEN 1 ELSE 0 END) AS AtList,
       SUM(CASE WHEN i.PricePerUnit < ph.ListPricePerUnit THEN 1 ELSE 0 END) AS BelowList,
       SUM(CASE WHEN i.PricePerUnit > ph.ListPricePerUnit THEN 1 ELSE 0 END) AS AboveList,
       CAST(AVG(100.0 * (i.PricePerUnit - ph.ListPricePerUnit) / ph.ListPricePerUnit) AS DECIMAL(6,2)) AS AvgDeviationPct
FROM oil.ShipmentItems i
JOIN oil.Shipments s ON s.ShipmentID = i.ShipmentID
JOIN oil.ProductSpecs ps ON ps.ProductID = i.ProductID
JOIN ph ON ph.ProductID = i.ProductID AND s.ShipDate >= ph.EffectiveDate
       AND (ph.NextDate IS NULL OR s.ShipDate < ph.NextDate)
GROUP BY ps.ProductLine
ORDER BY ps.ProductLine''',
         note='Comparing with Products.PricePerUnit (the current price) instead would judge January lines against '
              'October prices.',
         expect=lambda d: d['Lines'].sum() == 492),
    dict(level=A, sub='Fleet', title='Vehicle and driver rule audit',
         q='Audit `ShipmentAssignments`: (1) the vehicle and (2) the driver belong to the shipment\'s carrier, (3) '
           'the vehicle holds the containers and (4) it is the smallest vehicle of that carrier that does. Return '
           'the assignments checked and the breaks of each rule.',
         sql='''SELECT COUNT(*) AS Assignments,
       SUM(CASE WHEN v.CarrierID <> s.CarrierID THEN 1 ELSE 0 END) AS VehicleOtherCarrier,
       SUM(CASE WHEN d.CarrierID <> s.CarrierID THEN 1 ELSE 0 END) AS DriverOtherCarrier,
       SUM(CASE WHEN v.CapacityContainers < s.UnitCount THEN 1 ELSE 0 END) AS TooSmall,
       SUM(CASE WHEN v.CapacityContainers > (SELECT MIN(v2.CapacityContainers) FROM oil.Vehicles v2
                                             WHERE v2.CarrierID = s.CarrierID AND v2.CapacityContainers >= s.UnitCount)
                THEN 1 ELSE 0 END) AS NotSmallest
FROM oil.ShipmentAssignments a
JOIN oil.Shipments s ON s.ShipmentID = a.ShipmentID
JOIN oil.Vehicles v ON v.VehicleID = a.VehicleID
JOIN oil.Drivers d ON d.DriverID = a.DriverID''',
         expect=lambda d: d.iloc[0, 0] == 240 and d.iloc[0, 1:].sum() == 0),
    dict(level=A, sub='Receivables', title='Invoice rule audit',
         q='Audit the invoices: `InvoiceAmount` = `ShipmentValue`; `DueDate` = `InvoiceDate` + the customer\'s '
           '`PaymentTermsDays`; `InvoiceDate` = the delivery date; the invoice customer is the delivery customer. '
           'Also count the delivered customer shipments that have **no** invoice.',
         sql='''SELECT COUNT(*) AS Invoices,
       SUM(CASE WHEN i.InvoiceAmount <> s.ShipmentValue THEN 1 ELSE 0 END) AS WrongAmount,
       SUM(CASE WHEN i.DueDate <> DATEADD(day, c.PaymentTermsDays, i.InvoiceDate) THEN 1 ELSE 0 END) AS WrongDueDate,
       SUM(CASE WHEN i.InvoiceDate <> CAST(d.DeliveredAt AS DATE) THEN 1 ELSE 0 END) AS NotOnDelivery,
       SUM(CASE WHEN i.CustomerID <> d.CustomerID THEN 1 ELSE 0 END) AS WrongCustomer,
       (SELECT COUNT(*) FROM oil.ShipmentDeliveries d2
        WHERE d2.DeliveredAt IS NOT NULL AND d2.CustomerID IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM oil.Invoices i2 WHERE i2.ShipmentID = d2.ShipmentID)) AS NotInvoiced
FROM oil.Invoices i
JOIN oil.Shipments s ON s.ShipmentID = i.ShipmentID
JOIN oil.Customers c ON c.CustomerID = i.CustomerID
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = i.ShipmentID''',
         expect=lambda d: d.iloc[0, 0] == 154 and d.iloc[0, 1:].sum() == 0),
    dict(level=A, sub='Receivables', title='Invoice status follows the payments',
         q='`InvoiceStatus` must follow the cash: Paid when payments sum to the amount, PartiallyPaid when some but '
           'less, Unpaid when none. Derive the status from `InvoicePayments` and count the invoices per stored status '
           'and derived status.',
         sql='''WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID)
SELECT i.InvoiceStatus AS Stored,
       CASE WHEN p.Paid IS NULL THEN 'Unpaid' WHEN p.Paid >= i.InvoiceAmount THEN 'Paid' ELSE 'PartiallyPaid' END AS Derived,
       COUNT(*) AS Invoices
FROM oil.Invoices i
LEFT JOIN p ON p.InvoiceID = i.InvoiceID
GROUP BY i.InvoiceStatus,
         CASE WHEN p.Paid IS NULL THEN 'Unpaid' WHEN p.Paid >= i.InvoiceAmount THEN 'Paid' ELSE 'PartiallyPaid' END
ORDER BY Stored''',
         expect=lambda d: len(d) == 3 and (d['Stored'] == d['Derived']).all()),
    dict(level=A, sub='Receivables', title='Who pays late',
         q='For Paid invoices, the payment date is the date of the **last** payment. Per customer `Industry`: paid '
           'invoices, how many were paid after the due date, the late share (one decimal) and the average days late '
           'of the late ones (one decimal).',
         sql='''WITH p AS (SELECT InvoiceID, MAX(PaymentDate) AS PaidOn FROM oil.InvoicePayments GROUP BY InvoiceID),
x AS (
    SELECT c.Industry, DATEDIFF(day, i.DueDate, p.PaidOn) AS DaysLate
    FROM oil.Invoices i
    JOIN p ON p.InvoiceID = i.InvoiceID
    JOIN oil.Customers c ON c.CustomerID = i.CustomerID
    WHERE i.InvoiceStatus = 'Paid'
)
SELECT Industry, COUNT(*) AS PaidInvoices, SUM(CASE WHEN DaysLate > 0 THEN 1 ELSE 0 END) AS PaidLate,
       CAST(100.0 * SUM(CASE WHEN DaysLate > 0 THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS LatePct,
       CAST(AVG(CASE WHEN DaysLate > 0 THEN 1.0 * DaysLate END) AS DECIMAL(6,1)) AS AvgDaysLate
FROM x
GROUP BY Industry
ORDER BY LatePct DESC''',
         expect=lambda d: d['PaidInvoices'].sum() == 132 and d['PaidLate'].sum() == 57),
    dict(level=A, sub='Receivables', title='Receivables aging',
         q='As of 2024-12-31, put every invoice with an open balance into an aging bucket by days past due: '
           '`Not due`, `1-30`, `31-60`, `61-90`, `90+`. Per bucket: invoices and open balance, in bucket order.',
         sql='''WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID),
o AS (
    SELECT i.InvoiceAmount - ISNULL(p.Paid, 0) AS OpenBalance, DATEDIFF(day, i.DueDate, '2024-12-31') AS PastDue
    FROM oil.Invoices i
    LEFT JOIN p ON p.InvoiceID = i.InvoiceID
    WHERE i.InvoiceAmount - ISNULL(p.Paid, 0) > 0
),
b AS (
    SELECT OpenBalance, CASE WHEN PastDue <= 0 THEN 1 WHEN PastDue <= 30 THEN 2 WHEN PastDue <= 60 THEN 3
                             WHEN PastDue <= 90 THEN 4 ELSE 5 END AS k
    FROM o
)
SELECT CASE k WHEN 1 THEN 'Not due' WHEN 2 THEN '1-30' WHEN 3 THEN '31-60' WHEN 4 THEN '61-90' ELSE '90+' END AS Bucket,
       COUNT(*) AS Invoices, SUM(OpenBalance) AS OpenBalance
FROM b
GROUP BY k
ORDER BY k''',
         expect=lambda d: d['Invoices'].sum() == 22),
    dict(level=A, sub='Receivables', title='Credit exposure',
         q='Per customer: open balance as of today (invoiced − paid), `CreditLimit` and utilization in percent (one '
           'decimal). Return the customers with an open balance, highest utilization first.',
         sql='''WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID),
o AS (
    SELECT i.CustomerID, SUM(i.InvoiceAmount - ISNULL(p.Paid, 0)) AS OpenBalance
    FROM oil.Invoices i LEFT JOIN p ON p.InvoiceID = i.InvoiceID
    GROUP BY i.CustomerID
)
SELECT c.CustomerName, c.Industry, o.OpenBalance, c.CreditLimit,
       CAST(100.0 * o.OpenBalance / c.CreditLimit AS DECIMAL(6,1)) AS UtilizationPct
FROM o
JOIN oil.Customers c ON c.CustomerID = o.CustomerID
WHERE o.OpenBalance > 0
ORDER BY UtilizationPct DESC, c.CustomerName'''),
    dict(level=A, sub='Trends', title='Running value by site type',
         q='Per `SiteType` and month: value shipped and the running total within the site type '
           '(`SUM() OVER (PARTITION BY ... ORDER BY ...)`).',
         sql='''WITH m AS (
    SELECT d.SiteType, DATEFROMPARTS(YEAR(s.ShipDate), MONTH(s.ShipDate), 1) AS Month, SUM(s.ShipmentValue) AS Value
    FROM oil.Shipments s
    JOIN oil.SiteDetails d ON d.SiteID = s.SiteID
    GROUP BY d.SiteType, DATEFROMPARTS(YEAR(s.ShipDate), MONTH(s.ShipDate), 1)
)
SELECT SiteType, Month, Value,
       SUM(Value) OVER (PARTITION BY SiteType ORDER BY Month ROWS UNBOUNDED PRECEDING) AS RunningValue
FROM m
ORDER BY SiteType, Month''',
         expect=lambda d: len(d) == 24),
    dict(level=A, sub='Sites', title='Top two sites per region',
         q='Rank the origin sites inside their `Region` by value shipped with `DENSE_RANK` and return the top two of '
           'each region with their share of the region (one decimal).',
         sql='''WITH v AS (
    SELECT st.Region, st.SiteName, SUM(s.ShipmentValue) AS Value
    FROM oil.Shipments s JOIN oil.Sites st ON st.SiteID = s.SiteID
    GROUP BY st.Region, st.SiteName
),
r AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY Region ORDER BY Value DESC) AS Rnk,
           100.0 * Value / SUM(Value) OVER (PARTITION BY Region) AS Share
    FROM v
)
SELECT Region, Rnk, SiteName, Value, CAST(Share AS DECIMAL(5,1)) AS SharePct
FROM r
WHERE Rnk <= 2
ORDER BY Region, Rnk''',
         expect=lambda d: len(d) == 8),
    dict(level=A, sub='Workflow', title='Time in each status',
         q='Pivot `ShipmentStatusHistory` to one row per shipment. For delivered shipments, per type: the average '
           'hours Pending → Open and Open → Closed (one decimal).',
         sql=f'''WITH h AS (
    SELECT ShipmentID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM oil.ShipmentStatusHistory
    GROUP BY ShipmentID
)
SELECT {TYPE.format(c='s.ShipmentType')} AS Type, COUNT(*) AS Shipments,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS HoursPending,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS HoursOpen
FROM h
JOIN oil.Shipments s ON s.ShipmentID = h.ShipmentID
WHERE h.ClosedAt IS NOT NULL
GROUP BY s.ShipmentType
ORDER BY s.ShipmentType''',
         expect=lambda d: d['Shipments'].sum() == 204),
    dict(level=A, sub='Safety', title='Incident rate per region',
         q='Safety teams compare incidents with activity. Per `Region`: shipments dispatched, incidents, lost work '
           'days and incidents per 100 shipments (two decimals). Aggregate shipments and incidents separately.',
         sql='''WITH sh AS (SELECT st.Region, COUNT(*) AS Shipments
            FROM oil.Shipments s JOIN oil.Sites st ON st.SiteID = s.SiteID GROUP BY st.Region),
inc AS (SELECT st.Region, COUNT(*) AS Incidents, SUM(i.LostWorkDays) AS LostDays
        FROM oil.SafetyIncidents i JOIN oil.Sites st ON st.SiteID = i.SiteID GROUP BY st.Region)
SELECT sh.Region, sh.Shipments, ISNULL(inc.Incidents, 0) AS Incidents, ISNULL(inc.LostDays, 0) AS LostDays,
       CAST(100.0 * ISNULL(inc.Incidents, 0) / sh.Shipments AS DECIMAL(6,2)) AS Per100Shipments
FROM sh
LEFT JOIN inc ON inc.Region = sh.Region
ORDER BY Per100Shipments DESC''',
         note='Joining incidents to shipments row by row would multiply each incident by the site\'s shipments.',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Customers', title='Days between deliveries',
         q='With `LAG`, find the days between consecutive deliveries to the same customer. Per `Industry`: customers '
           'with two or more deliveries, the average gap and the longest gap in days.',
         sql='''WITH d AS (
    SELECT d.CustomerID, CAST(d.DeliveredAt AS DATE) AS Day,
           LAG(CAST(d.DeliveredAt AS DATE)) OVER (PARTITION BY d.CustomerID ORDER BY d.DeliveredAt) AS PrevDay
    FROM oil.ShipmentDeliveries d
    WHERE d.CustomerID IS NOT NULL AND d.DeliveredAt IS NOT NULL
)
SELECT c.Industry, COUNT(DISTINCT d.CustomerID) AS Customers,
       CAST(AVG(1.0 * DATEDIFF(day, d.PrevDay, d.Day)) AS DECIMAL(6,1)) AS AvgGapDays,
       MAX(DATEDIFF(day, d.PrevDay, d.Day)) AS LongestGap
FROM d
JOIN oil.Customers c ON c.CustomerID = d.CustomerID
WHERE d.PrevDay IS NOT NULL
GROUP BY c.Industry
ORDER BY AvgGapDays''',
         expect=lambda d: len(d) == 5),
    dict(level=A, sub='Products', title='Product mix by region (pivot)',
         q='Pivot the value shipped by origin `Region` (rows) and `ProductLine` (one column per line: Compressor, Engine, '
           'Gear, Hydraulic, Transmission, Turbine) with conditional aggregation, plus a total column.',
         sql='''SELECT st.Region,
       SUM(CASE WHEN ps.ProductLine = 'Compressor Oil' THEN i.Quantity * i.PricePerUnit ELSE 0 END) AS Compressor,
       SUM(CASE WHEN ps.ProductLine = 'Engine Oil' THEN i.Quantity * i.PricePerUnit ELSE 0 END) AS Engine,
       SUM(CASE WHEN ps.ProductLine = 'Gear Oil' THEN i.Quantity * i.PricePerUnit ELSE 0 END) AS Gear,
       SUM(CASE WHEN ps.ProductLine = 'Hydraulic Oil' THEN i.Quantity * i.PricePerUnit ELSE 0 END) AS Hydraulic,
       SUM(CASE WHEN ps.ProductLine = 'Transmission Fluid' THEN i.Quantity * i.PricePerUnit ELSE 0 END) AS Transmission,
       SUM(CASE WHEN ps.ProductLine = 'Turbine Oil' THEN i.Quantity * i.PricePerUnit ELSE 0 END) AS Turbine,
       SUM(i.Quantity * i.PricePerUnit) AS Total
FROM oil.ShipmentItems i
JOIN oil.Shipments s ON s.ShipmentID = i.ShipmentID
JOIN oil.Sites st ON st.SiteID = s.SiteID
JOIN oil.ProductSpecs ps ON ps.ProductID = i.ProductID
GROUP BY st.Region
ORDER BY Total DESC''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Inventory', title='Months of stock cover',
         q='For each product: containers on hand across all sites, the average containers shipped per month in 2024 '
           '(total / 12, one decimal) and the months of cover (on hand / monthly average, one decimal). The ten '
           'products with the least cover; products never shipped have no cover figure and go last.',
         sql='''WITH onhand AS (SELECT ProductID, SUM(QuantityContainers) AS OnHand FROM oil.SiteInventory GROUP BY ProductID),
shipped AS (SELECT ProductID, SUM(Quantity) / 12.0 AS PerMonth FROM oil.ShipmentItems GROUP BY ProductID)
SELECT p.ProductCode, p.ProductName, o.OnHand, CAST(s.PerMonth AS DECIMAL(8,1)) AS PerMonth,
       CAST(o.OnHand / s.PerMonth AS DECIMAL(10,1)) AS MonthsCover
FROM oil.Products p
JOIN onhand o ON o.ProductID = p.ProductID
LEFT JOIN shipped s ON s.ProductID = p.ProductID
ORDER BY CASE WHEN s.PerMonth IS NULL THEN 1 ELSE 0 END, MonthsCover, p.ProductCode
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=A, sub='Fleet', title='Drivers across vehicle types',
         q='Which drivers drove more than one vehicle type? Per driver with two or more types: name, carrier, the '
           'types (`STRING_AGG` in alphabetical order, each once) and shipments.',
         sql='''WITH dt AS (
    SELECT a.DriverID, v.VehicleType, COUNT(*) AS Shipments
    FROM oil.ShipmentAssignments a JOIN oil.Vehicles v ON v.VehicleID = a.VehicleID
    GROUP BY a.DriverID, v.VehicleType
)
SELECT CONCAT(d.FirstName, ' ', d.LastName) AS Driver, c.CarrierName,
       STRING_AGG(dt.VehicleType, ', ') WITHIN GROUP (ORDER BY dt.VehicleType) AS VehicleTypes,
       SUM(dt.Shipments) AS Shipments
FROM dt
JOIN oil.Drivers d ON d.DriverID = dt.DriverID
JOIN oil.Carriers c ON c.CarrierID = d.CarrierID
GROUP BY d.DriverID, d.FirstName, d.LastName, c.CarrierName
HAVING COUNT(*) > 1
ORDER BY Shipments DESC, Driver''',
         note='Grouping first by driver and type makes each type appear once in STRING_AGG; SQL Server has no '
              'STRING_AGG(DISTINCT ...).'),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='A shipment fact view',
         q='''Create the view `oil.vw_ShipmentFacts` with **one row per shipment**: `ShipmentID`, `ShipDate`, `Type`
(Contract, Spot, Transfer), `Status`, `OriginSite`, `Region`, `SiteType`, `Carrier`, `VehicleType`, `Driver`, `Lines`,
`Containers`, `Litres`, `ShipmentValue`, `ListValue` (lines at the list price in effect on the ship date), `Customer`
(NULL for transfers), `DestinationSite` (NULL for customer shipments), `TransitHours` (NULL when not delivered),
`Condition`, `Invoiced` and `Paid` (0 when none). Aggregate lines and payments before joining. Then query it: per
`Type`, shipments, value, list value, price realization (value / list value in percent, two decimals), invoiced and
paid.

Acceptance checks: the view has 240 rows and its `SUM(ShipmentValue)` equals the `Shipments` total; the query returns
{rows} rows, and the first one is: {first}.''',
         sql=['''CREATE VIEW oil.vw_ShipmentFacts AS
WITH ph AS (
    SELECT ProductID, EffectiveDate, ListPricePerUnit,
           LEAD(EffectiveDate) OVER (PARTITION BY ProductID ORDER BY EffectiveDate) AS NextDate
    FROM oil.ProductPriceHistory
),
li AS (
    SELECT i.ShipmentID, COUNT(*) AS Lines, SUM(i.Quantity) AS Containers, SUM(i.Quantity * ps.PackSizeLitres) AS Litres,
           SUM(i.Quantity * ph.ListPricePerUnit) AS ListValue
    FROM oil.ShipmentItems i
    JOIN oil.Shipments s ON s.ShipmentID = i.ShipmentID
    JOIN oil.ProductSpecs ps ON ps.ProductID = i.ProductID
    JOIN ph ON ph.ProductID = i.ProductID AND s.ShipDate >= ph.EffectiveDate
           AND (ph.NextDate IS NULL OR s.ShipDate < ph.NextDate)
    GROUP BY i.ShipmentID
),
inv AS (
    SELECT i.ShipmentID, SUM(i.InvoiceAmount) AS Invoiced, SUM(ISNULL(p.Paid, 0)) AS Paid
    FROM oil.Invoices i
    LEFT JOIN (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID) p
           ON p.InvoiceID = i.InvoiceID
    GROUP BY i.ShipmentID
)
SELECT s.ShipmentID, s.ShipDate,
       CASE s.ShipmentType WHEN 'A' THEN 'Contract' WHEN 'B' THEN 'Spot' ELSE 'Transfer' END AS Type, s.Status,
       st.SiteName AS OriginSite, st.Region, sd.SiteType, c.CarrierName AS Carrier, v.VehicleType,
       CONCAT(dr.FirstName, ' ', dr.LastName) AS Driver, li.Lines, li.Containers, li.Litres, s.ShipmentValue,
       li.ListValue, cu.CustomerName AS Customer, ds.SiteName AS DestinationSite,
       CASE WHEN d.DeliveredAt IS NOT NULL THEN DATEDIFF(minute, s.DispatchedAt, d.DeliveredAt) / 60.0 END AS TransitHours,
       d.DeliveryCondition AS Condition, ISNULL(inv.Invoiced, 0) AS Invoiced, ISNULL(inv.Paid, 0) AS Paid
FROM oil.Shipments s
JOIN oil.Sites st ON st.SiteID = s.SiteID
JOIN oil.SiteDetails sd ON sd.SiteID = s.SiteID
JOIN oil.Carriers c ON c.CarrierID = s.CarrierID
JOIN oil.ShipmentAssignments a ON a.ShipmentID = s.ShipmentID
JOIN oil.Vehicles v ON v.VehicleID = a.VehicleID
JOIN oil.Drivers dr ON dr.DriverID = a.DriverID
JOIN li ON li.ShipmentID = s.ShipmentID
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = s.ShipmentID
LEFT JOIN oil.Customers cu ON cu.CustomerID = d.CustomerID
LEFT JOIN oil.Sites ds ON ds.SiteID = d.DestinationSiteID
LEFT JOIN inv ON inv.ShipmentID = s.ShipmentID''',
              '''SELECT Type, COUNT(*) AS Shipments, SUM(ShipmentValue) AS Value, SUM(ListValue) AS ListValue,
       CAST(100.0 * SUM(ShipmentValue) / SUM(ListValue) AS DECIMAL(6,2)) AS RealizationPct,
       SUM(Invoiced) AS Invoiced, SUM(Paid) AS Paid,
       (SELECT COUNT(*) FROM oil.vw_ShipmentFacts) AS ViewRows,
       (SELECT SUM(ShipmentValue) FROM oil.vw_ShipmentFacts) - (SELECT SUM(ShipmentValue) FROM oil.Shipments) AS ValueCheck
FROM oil.vw_ShipmentFacts
GROUP BY Type
ORDER BY Value DESC'''],
         expect=lambda d: len(d) == 3 and d['ViewRows'].iloc[0] == 240 and d['ValueCheck'].iloc[0] == 0),
    dict(level=E, sub='Receivables', title='Customer statement as of year end',
         q='''Create the view `oil.vw_CustomerAR` with **one row per customer** (all 80, including those never
invoiced): `CustomerName`, `Industry`, `CreditLimit`, `PaymentTermsDays`, `Invoices`, `Invoiced`, `Paid`, `OpenBalance`,
`Over90Balance` (open balance of invoices more than 90 days past due on 2024-12-31), `OldestDueDate` of an open
invoice, `PaidLateCount` (invoices whose last payment came after the due date) and `CreditAvailable` (limit − open
balance). Then query it: per `Industry`, customers, invoiced, open, the balance over 90 days and its share of open in
percent (one decimal, NULL when nothing is open), and the invoices paid late.

Acceptance checks: the view has 80 rows and `SUM(OpenBalance)` is 150,791.75; the query returns {rows} rows, and the
first one is: {first}.''',
         sql=['''CREATE VIEW oil.vw_CustomerAR AS
WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid, MAX(PaymentDate) AS LastPaid FROM oil.InvoicePayments GROUP BY InvoiceID),
iv AS (
    SELECT i.CustomerID, COUNT(*) AS Invoices, SUM(i.InvoiceAmount) AS Invoiced, SUM(ISNULL(p.Paid, 0)) AS Paid,
           SUM(CASE WHEN DATEDIFF(day, i.DueDate, '2024-12-31') > 90 THEN i.InvoiceAmount - ISNULL(p.Paid, 0) ELSE 0 END)
               AS Over90,
           MIN(CASE WHEN i.InvoiceAmount > ISNULL(p.Paid, 0) THEN i.DueDate END) AS OldestDueDate,
           SUM(CASE WHEN p.LastPaid > i.DueDate THEN 1 ELSE 0 END) AS PaidLateCount
    FROM oil.Invoices i
    LEFT JOIN p ON p.InvoiceID = i.InvoiceID
    GROUP BY i.CustomerID
)
SELECT c.CustomerID, c.CustomerName, c.Industry, c.CreditLimit, c.PaymentTermsDays,
       ISNULL(iv.Invoices, 0) AS Invoices, ISNULL(iv.Invoiced, 0) AS Invoiced, ISNULL(iv.Paid, 0) AS Paid,
       ISNULL(iv.Invoiced, 0) - ISNULL(iv.Paid, 0) AS OpenBalance, ISNULL(iv.Over90, 0) AS Over90Balance,
       iv.OldestDueDate, ISNULL(iv.PaidLateCount, 0) AS PaidLateCount,
       c.CreditLimit - (ISNULL(iv.Invoiced, 0) - ISNULL(iv.Paid, 0)) AS CreditAvailable
FROM oil.Customers c
LEFT JOIN iv ON iv.CustomerID = c.CustomerID''',
              '''SELECT Industry, COUNT(*) AS Customers, SUM(Invoiced) AS Invoiced, SUM(OpenBalance) AS OpenBalance,
       SUM(Over90Balance) AS Over90,
       CAST(100.0 * SUM(Over90Balance) / NULLIF(SUM(OpenBalance), 0) AS DECIMAL(5,1)) AS Over90Pct,
       SUM(PaidLateCount) AS PaidLate,
       (SELECT COUNT(*) FROM oil.vw_CustomerAR) AS ViewRows
FROM oil.vw_CustomerAR
GROUP BY Industry
ORDER BY OpenBalance DESC'''],
         expect=lambda d: len(d) == 5 and d['ViewRows'].iloc[0] == 80 and float(d['OpenBalance'].sum()) == 150791.75),
    dict(level=E, sub='Carriers', title='A carrier scorecard',
         q='''One row per carrier that carried shipments: `Shipments`, `Value`, `AvgTransitHours` (delivered, one
decimal), `DamagePct` (Minor damage / delivered, one decimal), `FillPct` (average `UnitCount / CapacityContainers` of
the assigned vehicles, one decimal), `DriversUsed`, `VehiclesUsed` and `FleetSize`. Rank them by a score =
`FillPct` − 2 × `AvgTransitHours` / 10 − 5 × `DamagePct` and return the ten best.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH s AS (
    SELECT s.CarrierID, COUNT(*) AS Shipments, SUM(s.ShipmentValue) AS Value,
           AVG(CASE WHEN d.DeliveredAt IS NOT NULL THEN DATEDIFF(minute, s.DispatchedAt, d.DeliveredAt) / 60.0 END) AS AvgTransitHours,
           100.0 * SUM(CASE WHEN d.DeliveryCondition = 'Minor damage' THEN 1 ELSE 0 END)
                 / NULLIF(SUM(CASE WHEN d.DeliveredAt IS NOT NULL THEN 1 ELSE 0 END), 0) AS DamagePct,
           AVG(100.0 * s.UnitCount / v.CapacityContainers) AS FillPct,
           COUNT(DISTINCT a.DriverID) AS DriversUsed, COUNT(DISTINCT a.VehicleID) AS VehiclesUsed
    FROM oil.Shipments s
    JOIN oil.ShipmentDeliveries d ON d.ShipmentID = s.ShipmentID
    JOIN oil.ShipmentAssignments a ON a.ShipmentID = s.ShipmentID
    JOIN oil.Vehicles v ON v.VehicleID = a.VehicleID
    GROUP BY s.CarrierID
),
f AS (SELECT CarrierID, COUNT(*) AS FleetSize FROM oil.Vehicles GROUP BY CarrierID)
SELECT c.CarrierName, s.Shipments, s.Value, CAST(s.AvgTransitHours AS DECIMAL(6,1)) AS AvgTransitHours,
       CAST(ISNULL(s.DamagePct, 0) AS DECIMAL(5,1)) AS DamagePct, CAST(s.FillPct AS DECIMAL(5,1)) AS FillPct,
       s.DriversUsed, s.VehiclesUsed, f.FleetSize,
       CAST(s.FillPct - 2 * ISNULL(s.AvgTransitHours, 0) / 10 - 5 * ISNULL(s.DamagePct, 0) AS DECIMAL(8,2)) AS Score
FROM s
JOIN oil.Carriers c ON c.CarrierID = s.CarrierID
JOIN f ON f.CarrierID = s.CarrierID
ORDER BY Score DESC, c.CarrierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         note='A carrier whose shipments are all still in transit has no transit time or damage rate yet; ISNULL '
              'keeps it rankable.',
         expect=lambda d: len(d) == 10),
    dict(level=E, sub='Sites', title='A site 360',
         q='''One row per site (all 50): `SiteName`, `Region`, `SiteType`, `ShipmentsOut`, `ValueOut`, `TransfersIn`
(transfers delivered to it), `OnHand` (inventory snapshot), `Capacity`, `FillPct` (one decimal), `Incidents`,
`LostDays`, and a `Flag`: `Over capacity` when on hand exceeds capacity, else `Safety review` when it has 2 or more
incidents, else `OK`. Aggregate each source separately. Return the flagged sites, over-capacity first, then by fill.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH outb AS (SELECT SiteID, COUNT(*) AS ShipmentsOut, SUM(ShipmentValue) AS ValueOut FROM oil.Shipments GROUP BY SiteID),
inb AS (SELECT DestinationSiteID AS SiteID, COUNT(*) AS TransfersIn FROM oil.ShipmentDeliveries
        WHERE DestinationSiteID IS NOT NULL AND DeliveredAt IS NOT NULL GROUP BY DestinationSiteID),
inv AS (SELECT SiteID, SUM(QuantityContainers) AS OnHand FROM oil.SiteInventory GROUP BY SiteID),
inc AS (SELECT SiteID, COUNT(*) AS Incidents, SUM(LostWorkDays) AS LostDays FROM oil.SafetyIncidents GROUP BY SiteID),
site AS (
    SELECT s.SiteName, s.Region, d.SiteType, ISNULL(outb.ShipmentsOut, 0) AS ShipmentsOut,
           ISNULL(outb.ValueOut, 0) AS ValueOut, ISNULL(inb.TransfersIn, 0) AS TransfersIn, ISNULL(inv.OnHand, 0) AS OnHand,
           d.StorageCapacityContainers AS Capacity, 100.0 * ISNULL(inv.OnHand, 0) / d.StorageCapacityContainers AS Fill,
           ISNULL(inc.Incidents, 0) AS Incidents, ISNULL(inc.LostDays, 0) AS LostDays
    FROM oil.Sites s
    JOIN oil.SiteDetails d ON d.SiteID = s.SiteID
    LEFT JOIN outb ON outb.SiteID = s.SiteID
    LEFT JOIN inb ON inb.SiteID = s.SiteID
    LEFT JOIN inv ON inv.SiteID = s.SiteID
    LEFT JOIN inc ON inc.SiteID = s.SiteID
),
flagged AS (
    SELECT *, CASE WHEN OnHand > Capacity THEN 'Over capacity' WHEN Incidents >= 2 THEN 'Safety review' ELSE 'OK' END AS Flag
    FROM site
)
SELECT SiteName, Region, SiteType, ShipmentsOut, ValueOut, TransfersIn, OnHand, Capacity,
       CAST(Fill AS DECIMAL(6,1)) AS FillPct, Incidents, LostDays, Flag
FROM flagged
WHERE Flag <> 'OK'
ORDER BY CASE Flag WHEN 'Over capacity' THEN 1 ELSE 2 END, Fill DESC''',
         expect=lambda d: (d['Flag'] == 'Over capacity').sum() == 17),
    dict(level=E, sub='Prices', title='Monthly price realization',
         q='''Pricing wants a monthly view of what was charged against list. Per ship month and `ProductLine`: value
charged, value at the list price in effect on the ship date (as-of join on `ProductPriceHistory`), the variance
(charged − list) and realization in percent (two decimals). Then keep only the product line and month with the worst
realization of each product line (`ROW_NUMBER`).

Acceptance checks: {rows} rows; the first is {first}.''',
         sql='''WITH ph AS (
    SELECT ProductID, EffectiveDate, ListPricePerUnit,
           LEAD(EffectiveDate) OVER (PARTITION BY ProductID ORDER BY EffectiveDate) AS NextDate
    FROM oil.ProductPriceHistory
),
m AS (
    SELECT ps.ProductLine, DATEFROMPARTS(YEAR(s.ShipDate), MONTH(s.ShipDate), 1) AS Month,
           SUM(i.Quantity * i.PricePerUnit) AS Charged, SUM(i.Quantity * ph.ListPricePerUnit) AS AtList
    FROM oil.ShipmentItems i
    JOIN oil.Shipments s ON s.ShipmentID = i.ShipmentID
    JOIN oil.ProductSpecs ps ON ps.ProductID = i.ProductID
    JOIN ph ON ph.ProductID = i.ProductID AND s.ShipDate >= ph.EffectiveDate
           AND (ph.NextDate IS NULL OR s.ShipDate < ph.NextDate)
    GROUP BY ps.ProductLine, DATEFROMPARTS(YEAR(s.ShipDate), MONTH(s.ShipDate), 1)
),
r AS (
    SELECT *, 100.0 * Charged / AtList AS Realization,
           ROW_NUMBER() OVER (PARTITION BY ProductLine ORDER BY 1.0 * Charged / AtList, Month) AS rn
    FROM m
)
SELECT ProductLine, Month, Charged, AtList, Charged - AtList AS Variance, CAST(Realization AS DECIMAL(6,2)) AS RealizationPct
FROM r
WHERE rn = 1
ORDER BY RealizationPct''',
         expect=lambda d: len(d) == 6),
]
