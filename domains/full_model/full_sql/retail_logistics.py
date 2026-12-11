"""Maple & Main Distribution: SQL questions on the full source system (all 16 tables). Built by full_sql_bank.py."""
B, I, A, E = 'Beginner', 'Intermediate', 'Advanced', 'Expert'

COMPANY = 'Maple & Main Distribution'
INTRO = ('These questions use the whole Maple & Main Distribution source system, not only the five course tables: '
         'the pickup stations and sorting hubs, customer addresses and the route of every shipment, carrier fleets, '
         'drivers and rate cards, doorstep delivery attempts, monthly carrier invoices, package claims, delivery '
         'ratings and the shipment status history. They are the questions a parcel network answers every week: '
         'which packages are late and why, what a shipment really costs against what it is charged, whether the '
         'carrier bills reconcile, and which carriers, hubs and drivers need attention. Read the [full data '
         'dictionary](../../lakehouse/README.md) first. Rules the answers rely on: `ShipmentCategory` A = standard, '
         'B = express, C = freight; `DeclaredPackages` equals the package rows; Closed shipments are delivered, Open '
         'in transit, Pending picked up and waiting for linehaul; `TrackingEvents` is append-only (take the latest '
         'scan, do not count scans as packages) and scans join to `Hubs` by `LocationName` = `HubName`; a package is '
         'late when its Delivered scan falls after `PromisedDate`; the rated cost of a package is `BaseCharge` + '
         '`PerKgCharge` × `WeightKg` from its carrier\'s rate band (from inclusive, to exclusive); carrier invoices '
         'bill the Closed shipments of the month at their `FreightCharge`.')

CAT = "CASE {c} WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END"

# one row per package: pickup, first sort scan, delivery scan and whether it was late
PKG = '''SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate'''

# rated cost of every package from its carrier's rate band
RATED = '''SELECT p.PackageID, p.ShipmentID, r.BaseCharge + r.PerKgCharge * p.WeightKg AS RatedCost
    FROM retail_logistics.ShipmentPackages p
    JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
    JOIN retail_logistics.CarrierRates r ON r.CarrierID = s.CarrierID
         AND p.WeightKg >= r.WeightFromKg AND p.WeightKg < r.WeightToKg'''

QUESTIONS = [
    # ------------------------------------------------------------------ Beginner
    dict(level=B, sub='Carriers', title='Carriers, fleets and drivers',
         q='Per `ServiceLevel`: carriers, vehicles, total fleet capacity in kg and drivers. Count vehicles and '
           'drivers per carrier first so the two do not multiply each other.',
         sql='''WITH v AS (SELECT CarrierID, COUNT(*) AS Vehicles, SUM(CapacityKg) AS CapacityKg FROM retail_logistics.Vehicles GROUP BY CarrierID),
d AS (SELECT CarrierID, COUNT(*) AS Drivers FROM retail_logistics.Drivers GROUP BY CarrierID)
SELECT c.ServiceLevel, COUNT(*) AS Carriers, SUM(v.Vehicles) AS Vehicles, SUM(v.CapacityKg) AS CapacityKg, SUM(d.Drivers) AS Drivers
FROM retail_logistics.Carriers c
LEFT JOIN v ON v.CarrierID = c.CarrierID
LEFT JOIN d ON d.CarrierID = c.CarrierID
GROUP BY c.ServiceLevel
ORDER BY Carriers DESC''',
         expect=lambda d: d['Vehicles'].sum() == 150 and d['Drivers'].sum() == 150),
    dict(level=B, sub='Network', title='Hubs by type and region',
         q='Count the hubs per `Region` and `HubType`, with the number of states.',
         sql='''SELECT Region, HubType, COUNT(*) AS Hubs, COUNT(DISTINCT State) AS States
FROM retail_logistics.Hubs
GROUP BY Region, HubType
ORDER BY Region, HubType''',
         expect=lambda d: len(d) == 8),
    dict(level=B, sub='Shipments', title='Shipments by status and category',
         q='Count the shipments, declared packages and total `FreightCharge` per `Status` and category, with the '
           'category shown as Standard (A), Express (B) or Freight (C).',
         sql=f'''SELECT Status, {CAT.format(c='ShipmentCategory')} AS Category, COUNT(*) AS Shipments,
       SUM(DeclaredPackages) AS Packages, SUM(FreightCharge) AS Freight
FROM retail_logistics.Shipments
GROUP BY Status, ShipmentCategory
ORDER BY Status, Category''',
         expect=lambda d: len(d) == 9),
    dict(level=B, sub='Packages', title='Packages by weight band',
         q='Put the packages into the rate-card bands `0-10 kg`, `10-30 kg` and `30+ kg` (from inclusive, to '
           'exclusive): packages, total weight and the heaviest package.',
         sql='''SELECT CASE WHEN WeightKg < 10 THEN '0-10 kg' WHEN WeightKg < 30 THEN '10-30 kg' ELSE '30+ kg' END AS Band,
       COUNT(*) AS Packages, SUM(WeightKg) AS TotalKg, MAX(WeightKg) AS Heaviest
FROM retail_logistics.ShipmentPackages
GROUP BY CASE WHEN WeightKg < 10 THEN '0-10 kg' WHEN WeightKg < 30 THEN '10-30 kg' ELSE '30+ kg' END
ORDER BY MIN(WeightKg)''',
         expect=lambda d: len(d) == 3 and d['Packages'].sum() == 427),
    dict(level=B, sub='Tracking', title='Scans by status',
         q='Per `EventStatus` in `TrackingEvents`: scans, distinct packages, and the first and last `ScanTime`.',
         sql='''SELECT EventStatus, COUNT(*) AS Scans, COUNT(DISTINCT PackageID) AS Packages, MIN(ScanTime) AS First, MAX(ScanTime) AS Last
FROM retail_logistics.TrackingEvents
GROUP BY EventStatus
ORDER BY Scans DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Deliveries', title='Doorstep attempts',
         q='Per `AttemptOutcome`: attempts, packages and drivers involved.',
         sql='''SELECT AttemptOutcome, COUNT(*) AS Attempts, COUNT(DISTINCT PackageID) AS Packages, COUNT(DISTINCT DriverID) AS Drivers
FROM retail_logistics.DeliveryAttempts
GROUP BY AttemptOutcome
ORDER BY Attempts DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Claims', title='Claims by type and status',
         q='Per `ClaimType` and `ClaimStatus`: claims and total `ClaimAmount`.',
         sql='''SELECT ClaimType, ClaimStatus, COUNT(*) AS Claims, SUM(ClaimAmount) AS Amount
FROM retail_logistics.PackageClaims
GROUP BY ClaimType, ClaimStatus
ORDER BY ClaimType, ClaimStatus''',
         expect=lambda d: d['Claims'].sum() == 30),
    dict(level=B, sub='Ratings', title='Rating distribution',
         q='Per `Rating` with its `RatingComment`: ratings and their share of all ratings in percent (one decimal).',
         sql='''SELECT Rating, RatingComment, COUNT(*) AS Ratings,
       CAST(100.0 * COUNT(*) / (SELECT COUNT(*) FROM retail_logistics.DeliveryRatings) AS DECIMAL(5,1)) AS SharePct
FROM retail_logistics.DeliveryRatings
GROUP BY Rating, RatingComment
ORDER BY Rating DESC''',
         expect=lambda d: len(d) == 5),
    dict(level=B, sub='Rates', title='The rate card',
         q='Per weight band of `CarrierRates`: carriers, and the lowest and highest `BaseCharge` and `PerKgCharge`.',
         sql='''SELECT WeightFromKg, WeightToKg, COUNT(*) AS Carriers, MIN(BaseCharge) AS MinBase, MAX(BaseCharge) AS MaxBase,
       MIN(PerKgCharge) AS MinPerKg, MAX(PerKgCharge) AS MaxPerKg
FROM retail_logistics.CarrierRates
GROUP BY WeightFromKg, WeightToKg
ORDER BY WeightFromKg''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Shipments', title='Shipments per month',
         q='Per month of `ShipDate` (its first day, with `DATEFROMPARTS`): shipments, packages and freight.',
         sql='''SELECT DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1) AS Month, COUNT(*) AS Shipments,
       SUM(DeclaredPackages) AS Packages, SUM(FreightCharge) AS Freight
FROM retail_logistics.Shipments
GROUP BY DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1)
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=B, sub='Customers', title='Addresses per region',
         q='Per customer `Region`: customers, how many also have a Billing address and the distinct states of their '
           'Delivery address.',
         sql='''SELECT c.Region, COUNT(*) AS Customers,
       SUM(CASE WHEN b.AddressID IS NOT NULL THEN 1 ELSE 0 END) AS WithBilling,
       COUNT(DISTINCT d.State) AS States
FROM retail_logistics.Customers c
JOIN retail_logistics.CustomerAddresses d ON d.CustomerID = c.CustomerID AND d.IsPrimary = 1
LEFT JOIN retail_logistics.CustomerAddresses b ON b.CustomerID = c.CustomerID AND b.AddressType = 'Billing'
GROUP BY c.Region
ORDER BY Customers DESC''',
         expect=lambda d: d['Customers'].sum() == 100),
    dict(level=B, sub='Drivers', title='Drivers by hire year',
         q='Count the drivers per year of `HireDate`, with the number of carriers they work for.',
         sql='''SELECT YEAR(HireDate) AS HireYear, COUNT(*) AS Drivers, COUNT(DISTINCT CarrierID) AS Carriers
FROM retail_logistics.Drivers
GROUP BY YEAR(HireDate)
ORDER BY HireYear'''),
    dict(level=B, sub='Billing', title='Carrier invoices per month',
         q='Per `InvoiceMonth`: invoices, shipments billed and the amount.',
         sql='''SELECT InvoiceMonth, COUNT(*) AS Invoices, SUM(ShipmentCount) AS Shipments, SUM(InvoiceAmount) AS Amount
FROM retail_logistics.CarrierInvoices
GROUP BY InvoiceMonth
ORDER BY InvoiceMonth''',
         expect=lambda d: len(d) == 11),
    dict(level=B, sub='Status history', title='Workflow transitions',
         q='Count the rows of `ShipmentStatusHistory` per transition (`FromStatus` → `ToStatus`, `(new)` when the '
           'from-status is NULL), with the first and last `ChangedAt`.',
         sql='''SELECT CONCAT(COALESCE(FromStatus, '(new)'), ' -> ', ToStatus) AS Transition, COUNT(*) AS Changes,
       MIN(ChangedAt) AS First, MAX(ChangedAt) AS Last
FROM retail_logistics.ShipmentStatusHistory
GROUP BY COALESCE(FromStatus, '(new)'), ToStatus
ORDER BY Changes DESC''',
         expect=lambda d: len(d) == 3),
    dict(level=B, sub='Network', title='Busiest pickup stations',
         q='From `ShipmentDestinations`: shipments per origin hub. Return the ten busiest with their city and region.',
         sql='''SELECT h.HubName, h.City, h.Region, COUNT(*) AS Shipments
FROM retail_logistics.ShipmentDestinations d
JOIN retail_logistics.Hubs h ON h.HubID = d.OriginHubID
GROUP BY h.HubName, h.City, h.Region
ORDER BY Shipments DESC, h.HubName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),

    # ------------------------------------------------------------------ Intermediate
    dict(level=I, sub='Reconciliation', title='Declared packages against package rows',
         q='Count the package rows per shipment first, then compare with `DeclaredPackages`. Per `Status`: shipments, '
           'declared, rows, mismatches and the total weight.',
         sql='''WITH p AS (SELECT ShipmentID, COUNT(*) AS Rows_, SUM(WeightKg) AS Kg FROM retail_logistics.ShipmentPackages GROUP BY ShipmentID)
SELECT s.Status, COUNT(*) AS Shipments, SUM(s.DeclaredPackages) AS Declared, SUM(p.Rows_) AS PackageRows,
       SUM(CASE WHEN s.DeclaredPackages <> p.Rows_ THEN 1 ELSE 0 END) AS Mismatches, SUM(p.Kg) AS Kg
FROM retail_logistics.Shipments s
JOIN p ON p.ShipmentID = s.ShipmentID
GROUP BY s.Status
ORDER BY Shipments DESC''',
         expect=lambda d: d['Mismatches'].sum() == 0),
    dict(level=I, sub='Tracking', title='The latest scan of every package',
         q='Use `ROW_NUMBER` to keep only the latest scan of each package, then count the packages per shipment '
           '`Status` and latest scan status.',
         sql='''WITH last AS (
    SELECT PackageID, EventStatus,
           ROW_NUMBER() OVER (PARTITION BY PackageID ORDER BY ScanTime DESC, TrackingEventID DESC) AS Rn
    FROM retail_logistics.TrackingEvents
)
SELECT s.Status, l.EventStatus AS LatestScan, COUNT(*) AS Packages
FROM last l
JOIN retail_logistics.ShipmentPackages p ON p.PackageID = l.PackageID
JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
WHERE l.Rn = 1
GROUP BY s.Status, l.EventStatus
ORDER BY s.Status, LatestScan''',
         expect=lambda d: d['Packages'].sum() == 427),
    dict(level=I, sub='On time', title='Late packages by category',
         q='A package is late when its Delivered scan falls on a day after `PromisedDate`. Per category: delivered '
           'packages, late ones and the late share in percent (one decimal), and the promised days after ship date.',
         sql=f'''WITH pk AS (
    {PKG}
)
SELECT {CAT.format(c='s.ShipmentCategory')} AS Category, COUNT(*) AS Delivered,
       SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) AS Late,
       CAST(100.0 * SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS LatePct,
       MAX(DATEDIFF(day, s.ShipDate, pk.PromisedDate)) AS PromisedDays
FROM pk
JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
WHERE pk.DeliveredAt IS NOT NULL
GROUP BY s.ShipmentCategory
ORDER BY LatePct DESC''',
         expect=lambda d: d['Late'].sum() == 100),
    dict(level=I, sub='On time', title='Transit time by category',
         q='For delivered packages: per category, the average, shortest and longest hours from the PickedUp scan to '
           'the Delivered scan (one decimal).',
         sql=f'''WITH pk AS (
    {PKG}
)
SELECT {CAT.format(c='s.ShipmentCategory')} AS Category, COUNT(*) AS Packages,
       CAST(AVG(DATEDIFF(minute, pk.PickedUpAt, pk.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS AvgHours,
       CAST(MIN(DATEDIFF(minute, pk.PickedUpAt, pk.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS MinHours,
       CAST(MAX(DATEDIFF(minute, pk.PickedUpAt, pk.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS MaxHours
FROM pk
JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
WHERE pk.DeliveredAt IS NOT NULL
GROUP BY s.ShipmentCategory
ORDER BY AvgHours''',
         expect=lambda d: len(d) == 3),
    dict(level=I, sub='Costs', title='Freight charged against rated cost',
         q='Rate every package with its carrier\'s rate band (`BaseCharge + PerKgCharge × WeightKg`), sum it per '
           'shipment, and compare with `FreightCharge`. Per category: shipments, freight, rated cost and the markup '
           '(freight / rated cost, two decimals).',
         sql=f'''WITH r AS (
    {RATED}
),
s AS (SELECT ShipmentID, SUM(RatedCost) AS Rated FROM r GROUP BY ShipmentID)
SELECT {CAT.format(c='sh.ShipmentCategory')} AS Category, COUNT(*) AS Shipments, SUM(sh.FreightCharge) AS Freight,
       CAST(SUM(s.Rated) AS DECIMAL(12,2)) AS RatedCost,
       CAST(SUM(sh.FreightCharge) / SUM(s.Rated) AS DECIMAL(6,2)) AS Markup
FROM retail_logistics.Shipments sh
JOIN s ON s.ShipmentID = sh.ShipmentID
GROUP BY sh.ShipmentCategory
ORDER BY Markup DESC''',
         expect=lambda d: d['Shipments'].sum() == 240),
    dict(level=I, sub='Billing', title='Reconciling the carrier invoices',
         q='Rebuild the invoices from the Closed shipments (count and `FreightCharge` per carrier and ship month) and '
           'match them to `CarrierInvoices`. Per invoice month: invoices, the amount billed, the amount rebuilt and '
           'the invoices that do not match.',
         sql='''WITH c AS (
    SELECT CarrierID, DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1) AS InvoiceMonth,
           COUNT(*) AS Shipments, SUM(FreightCharge) AS Freight
    FROM retail_logistics.Shipments
    WHERE Status = 'Closed'
    GROUP BY CarrierID, DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1)
)
SELECT i.InvoiceMonth, COUNT(*) AS Invoices, SUM(i.InvoiceAmount) AS Billed, SUM(c.Freight) AS Rebuilt,
       SUM(CASE WHEN c.CarrierID IS NULL OR c.Shipments <> i.ShipmentCount OR c.Freight <> i.InvoiceAmount THEN 1 ELSE 0 END) AS Mismatches
FROM retail_logistics.CarrierInvoices i
LEFT JOIN c ON c.CarrierID = i.CarrierID AND c.InvoiceMonth = i.InvoiceMonth
GROUP BY i.InvoiceMonth
ORDER BY i.InvoiceMonth''',
         expect=lambda d: d['Mismatches'].sum() == 0 and d['Invoices'].sum() == 173),
    dict(level=I, sub='Deliveries', title='Failed attempts and redelivery',
         q='Join each failed attempt to the Delivered attempt of the same package. Per failed outcome: attempts, '
           'those redelivered the next day, and those redelivered by the same driver.',
         sql='''SELECT f.AttemptOutcome, COUNT(*) AS Failed,
       SUM(CASE WHEN DATEDIFF(day, f.AttemptAt, d.AttemptAt) = 1 THEN 1 ELSE 0 END) AS NextDay,
       SUM(CASE WHEN f.DriverID = d.DriverID THEN 1 ELSE 0 END) AS SameDriver
FROM retail_logistics.DeliveryAttempts f
JOIN retail_logistics.DeliveryAttempts d ON d.PackageID = f.PackageID AND d.AttemptOutcome = 'Delivered'
WHERE f.AttemptOutcome <> 'Delivered'
GROUP BY f.AttemptOutcome
ORDER BY Failed DESC''',
         expect=lambda d: d['Failed'].sum() == 40),
    dict(level=I, sub='Claims', title='Claims per carrier',
         q='Per carrier with claims: claims, the amount claimed, the amount approved and the packages it carried. '
           'Count the packages per carrier separately. Return the ten with the most claimed.',
         sql='''WITH pk AS (
    SELECT s.CarrierID, COUNT(*) AS Packages
    FROM retail_logistics.ShipmentPackages p JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
    GROUP BY s.CarrierID
),
cl AS (
    SELECT s.CarrierID, COUNT(*) AS Claims, SUM(c.ClaimAmount) AS Claimed,
           SUM(CASE WHEN c.ClaimStatus = 'Approved' THEN c.ClaimAmount ELSE 0 END) AS Approved
    FROM retail_logistics.PackageClaims c
    JOIN retail_logistics.ShipmentPackages p ON p.PackageID = c.PackageID
    JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
    GROUP BY s.CarrierID
)
SELECT c.CarrierName, c.ServiceLevel, cl.Claims, cl.Claimed, cl.Approved, pk.Packages
FROM cl
JOIN retail_logistics.Carriers c ON c.CarrierID = cl.CarrierID
JOIN pk ON pk.CarrierID = cl.CarrierID
ORDER BY cl.Claimed DESC, c.CarrierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Network', title='Shipments that cross regions',
         q='Compare the region of the origin pickup station with the customer\'s region. Per customer region: '
           'shipments, those picked up in the same region and the share in percent (one decimal).',
         sql='''SELECT c.Region, COUNT(*) AS Shipments,
       SUM(CASE WHEN h.Region = c.Region THEN 1 ELSE 0 END) AS SameRegion,
       CAST(100.0 * SUM(CASE WHEN h.Region = c.Region THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS SharePct
FROM retail_logistics.ShipmentDestinations d
JOIN retail_logistics.Shipments s ON s.ShipmentID = d.ShipmentID
JOIN retail_logistics.Customers c ON c.CustomerID = s.CustomerID
JOIN retail_logistics.Hubs h ON h.HubID = d.OriginHubID
GROUP BY c.Region
ORDER BY SharePct DESC''',
         expect=lambda d: d['Shipments'].sum() == 240),
    dict(level=I, sub='Ratings', title='Ratings by category',
         q='Per category: rated shipments, the average rating (two decimals), and the 1- and 2-star ratings.',
         sql=f'''SELECT {CAT.format(c='s.ShipmentCategory')} AS Category, COUNT(*) AS Ratings,
       CAST(AVG(1.0 * r.Rating) AS DECIMAL(4,2)) AS AvgRating,
       SUM(CASE WHEN r.Rating <= 2 THEN 1 ELSE 0 END) AS LowRatings
FROM retail_logistics.DeliveryRatings r
JOIN retail_logistics.Shipments s ON s.ShipmentID = r.ShipmentID
GROUP BY s.ShipmentCategory
ORDER BY AvgRating''',
         expect=lambda d: d['Ratings'].sum() == 69),
    dict(level=I, sub='Customers', title='Customers by shipments',
         q='Bucket the customers by number of shipments: `0`, `1`, `2-3`, `4+`. Per bucket: customers and their '
           'freight.',
         sql='''WITH c AS (
    SELECT c.CustomerID, COUNT(s.ShipmentID) AS Shipments, COALESCE(SUM(s.FreightCharge), 0) AS Freight
    FROM retail_logistics.Customers c
    LEFT JOIN retail_logistics.Shipments s ON s.CustomerID = c.CustomerID
    GROUP BY c.CustomerID
)
SELECT CASE WHEN Shipments = 0 THEN '0' WHEN Shipments = 1 THEN '1' WHEN Shipments <= 3 THEN '2-3' ELSE '4+' END AS Bucket,
       COUNT(*) AS Customers, SUM(Freight) AS Freight
FROM c
GROUP BY CASE WHEN Shipments = 0 THEN '0' WHEN Shipments = 1 THEN '1' WHEN Shipments <= 3 THEN '2-3' ELSE '4+' END
ORDER BY Bucket''',
         expect=lambda d: d['Customers'].sum() == 100),
    dict(level=I, sub='Drivers', title='Driver workload',
         q='Per driver: attempts, delivered and failed attempts, with the carrier. Return the ten drivers with the '
           'most attempts.',
         sql='''SELECT CONCAT(d.FirstName, ' ', d.LastName) AS Driver, c.CarrierName, COUNT(*) AS Attempts,
       SUM(CASE WHEN a.AttemptOutcome = 'Delivered' THEN 1 ELSE 0 END) AS Delivered,
       SUM(CASE WHEN a.AttemptOutcome <> 'Delivered' THEN 1 ELSE 0 END) AS Failed
FROM retail_logistics.DeliveryAttempts a
JOIN retail_logistics.Drivers d ON d.DriverID = a.DriverID
JOIN retail_logistics.Carriers c ON c.CarrierID = d.CarrierID
GROUP BY d.DriverID, d.FirstName, d.LastName, c.CarrierName
ORDER BY Attempts DESC, Driver
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         note='20 of the 150 drivers made no attempt at all: check with `NOT EXISTS`.',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Status history', title='Hours in each status',
         q='Pivot the status history to one row per shipment. Per category, for Closed shipments: shipments, average '
           'hours Pending → Open and Open → Closed (one decimal).',
         sql=f'''WITH h AS (
    SELECT ShipmentID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM retail_logistics.ShipmentStatusHistory
    GROUP BY ShipmentID
)
SELECT {CAT.format(c='s.ShipmentCategory')} AS Category, COUNT(*) AS Shipments,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS PendingHours,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS OpenHours
FROM h
JOIN retail_logistics.Shipments s ON s.ShipmentID = h.ShipmentID
WHERE h.ClosedAt IS NOT NULL
GROUP BY s.ShipmentCategory
ORDER BY Category''',
         note='Pending always lasts 8 hours: the first sort scan comes 8 hours after dispatch. The difference is in '
              'the Open phase.',
         expect=lambda d: d['Shipments'].sum() == 204),
    dict(level=I, sub='Network', title='Sorting hub throughput',
         q='Join the InTransit scans to `Hubs` by name: per sorting hub, the scans and the distinct shipments. Return '
           'the ten busiest.',
         sql='''SELECT h.HubName, h.Region, COUNT(*) AS Scans, COUNT(DISTINCT p.ShipmentID) AS Shipments
FROM retail_logistics.TrackingEvents t
JOIN retail_logistics.Hubs h ON h.HubName = t.LocationName
JOIN retail_logistics.ShipmentPackages p ON p.PackageID = t.PackageID
WHERE t.EventStatus = 'InTransit'
GROUP BY h.HubName, h.Region
ORDER BY Scans DESC, h.HubName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=I, sub='Open work', title='In transit at year end',
         q='For every Open shipment: reference, category, carrier, packages, and the days from its first InTransit '
           'scan to 2024-12-31. Order by days, longest first.',
         sql=f'''WITH f AS (
    SELECT p.ShipmentID, MIN(t.ScanTime) AS FirstInTransit
    FROM retail_logistics.TrackingEvents t
    JOIN retail_logistics.ShipmentPackages p ON p.PackageID = t.PackageID
    WHERE t.EventStatus = 'InTransit'
    GROUP BY p.ShipmentID
)
SELECT s.ShipmentReference, {CAT.format(c='s.ShipmentCategory')} AS Category, c.CarrierName, s.DeclaredPackages,
       DATEDIFF(day, f.FirstInTransit, '2024-12-31') AS DaysInTransit
FROM retail_logistics.Shipments s
JOIN f ON f.ShipmentID = s.ShipmentID
JOIN retail_logistics.Carriers c ON c.CarrierID = s.CarrierID
WHERE s.Status = 'Open'
ORDER BY DaysInTransit DESC, s.ShipmentReference''',
         expect=lambda d: len(d) == 24),

    # ------------------------------------------------------------------ Advanced
    dict(level=A, sub='Audit', title='Do the claims follow the rules?',
         q='Lost claims are only allowed on packages with no Delivered scan, Late claims only on packages delivered '
           'after the promised date. Per claim type: claims, those on an undelivered package, those on a late '
           'package, and the claims that break the rule.',
         sql=f'''WITH pk AS (
    {PKG}
)
SELECT c.ClaimType, COUNT(*) AS Claims,
       SUM(CASE WHEN pk.DeliveredAt IS NULL THEN 1 ELSE 0 END) AS Undelivered,
       SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) AS LatePackages,
       SUM(CASE WHEN (c.ClaimType = 'Lost' AND pk.DeliveredAt IS NOT NULL)
                  OR (c.ClaimType = 'Late' AND NOT CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate) THEN 1 ELSE 0 END) AS Broken
FROM retail_logistics.PackageClaims c
JOIN pk ON pk.PackageID = c.PackageID
GROUP BY c.ClaimType
ORDER BY Claims DESC''',
         expect=lambda d: d['Broken'].sum() == 0),
    dict(level=A, sub='Ranking', title='Best carriers per service level',
         q='Per carrier: delivered packages and the on-time share. Rank the carriers inside their service level with '
           '`RANK()` by on-time share (ties: more packages first), only carriers with at least 5 delivered packages, '
           'and return the top two of each level.',
         sql=f'''WITH pk AS (
    {PKG}
),
c AS (
    SELECT s.CarrierID, COUNT(*) AS Delivered,
           100.0 * SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) <= pk.PromisedDate THEN 1 ELSE 0 END) / COUNT(*) AS OnTimePct
    FROM pk JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
    WHERE pk.DeliveredAt IS NOT NULL
    GROUP BY s.CarrierID
    HAVING COUNT(*) >= 5
),
r AS (
    SELECT cr.ServiceLevel, cr.CarrierName, c.Delivered, CAST(c.OnTimePct AS DECIMAL(5,1)) AS OnTimePct,
           RANK() OVER (PARTITION BY cr.ServiceLevel ORDER BY c.OnTimePct DESC, c.Delivered DESC) AS Rnk
    FROM c JOIN retail_logistics.Carriers cr ON cr.CarrierID = c.CarrierID
)
SELECT ServiceLevel, Rnk, CarrierName, Delivered, OnTimePct
FROM r
WHERE Rnk <= 2
ORDER BY ServiceLevel, Rnk, CarrierName'''),
    dict(level=A, sub='Trends', title='Monthly freight with growth',
         q='Per ship month: freight of Closed and Open shipments, the running total with `SUM() OVER` and the change '
           'from the previous month in percent with `LAG` (one decimal).',
         sql='''WITH m AS (
    SELECT DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1) AS Month, SUM(FreightCharge) AS Freight
    FROM retail_logistics.Shipments
    WHERE Status IN ('Closed', 'Open')
    GROUP BY DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1)
)
SELECT Month, Freight, SUM(Freight) OVER (ORDER BY Month) AS RunningTotal,
       CAST(100.0 * (Freight - LAG(Freight) OVER (ORDER BY Month)) / LAG(Freight) OVER (ORDER BY Month) AS DECIMAL(6,1)) AS ChangePct
FROM m
ORDER BY Month''',
         expect=lambda d: len(d) == 12),
    dict(level=A, sub='Customers', title='Days between shipments',
         q='Use `LAG` for the days between each customer\'s consecutive shipments. Per customer region: customers '
           'with a repeat shipment, average gap (one decimal), shortest and longest.',
         sql='''WITH g AS (
    SELECT CustomerID,
           DATEDIFF(day, LAG(ShipDate) OVER (PARTITION BY CustomerID ORDER BY ShipDate, ShipmentID), ShipDate) AS Gap
    FROM retail_logistics.Shipments
)
SELECT c.Region, COUNT(DISTINCT g.CustomerID) AS Customers, CAST(AVG(1.0 * g.Gap) AS DECIMAL(6,1)) AS AvgGap,
       MIN(g.Gap) AS Shortest, MAX(g.Gap) AS Longest
FROM g
JOIN retail_logistics.Customers c ON c.CustomerID = g.CustomerID
WHERE g.Gap IS NOT NULL
GROUP BY c.Region
ORDER BY AvgGap''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Tracking', title='Scan completeness',
         q='For every package, check which of the three scans it has. Per shipment `Status`: packages, and those '
           'with a PickedUp, an InTransit and a Delivered scan. Pending packages should have only the pickup, Open '
           'ones no delivery.',
         sql=f'''WITH pk AS (
    {PKG}
)
SELECT s.Status, COUNT(*) AS Packages, COUNT(pk.PickedUpAt) AS PickedUp, COUNT(pk.InTransitAt) AS InTransit,
       COUNT(pk.DeliveredAt) AS Delivered
FROM pk
JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
GROUP BY s.Status
ORDER BY Packages DESC''',
         expect=lambda d: d['Packages'].sum() == 427),
    dict(level=A, sub='On time', title='How late were the late packages?',
         q='For delivered packages, count the days late (Delivered scan date − `PromisedDate`, 0 when on time) and '
           'pivot them by category: `On time`, `1 day`, `2 days`, `3+ days`.',
         sql=f'''WITH pk AS (
    {PKG}
),
d AS (
    SELECT s.ShipmentCategory,
           CASE WHEN DATEDIFF(day, pk.PromisedDate, CAST(pk.DeliveredAt AS DATE)) < 0 THEN 0
                ELSE DATEDIFF(day, pk.PromisedDate, CAST(pk.DeliveredAt AS DATE)) END AS DaysLate
    FROM pk JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
    WHERE pk.DeliveredAt IS NOT NULL
)
SELECT {CAT.format(c='ShipmentCategory')} AS Category,
       SUM(CASE WHEN DaysLate = 0 THEN 1 ELSE 0 END) AS OnTime,
       SUM(CASE WHEN DaysLate = 1 THEN 1 ELSE 0 END) AS OneDay,
       SUM(CASE WHEN DaysLate = 2 THEN 1 ELSE 0 END) AS TwoDays,
       SUM(CASE WHEN DaysLate >= 3 THEN 1 ELSE 0 END) AS ThreePlus
FROM d
GROUP BY ShipmentCategory
ORDER BY Category''',
         expect=lambda d: len(d) == 3),
    dict(level=A, sub='Ratings', title='Do failed attempts hurt ratings?',
         q='Mark each rated shipment by whether any of its packages had a failed doorstep attempt and whether any '
           'was late. Per combination: rated shipments and the average rating (two decimals). Aggregate per shipment '
           'first.',
         sql=f'''WITH pk AS (
    {PKG}
),
f AS (SELECT DISTINCT p.ShipmentID FROM retail_logistics.DeliveryAttempts a
      JOIN retail_logistics.ShipmentPackages p ON p.PackageID = a.PackageID WHERE a.AttemptOutcome <> 'Delivered'),
l AS (SELECT DISTINCT ShipmentID FROM pk WHERE CAST(DeliveredAt AS DATE) > PromisedDate)
SELECT CASE WHEN f.ShipmentID IS NULL THEN 'No' ELSE 'Yes' END AS FailedAttempt,
       CASE WHEN l.ShipmentID IS NULL THEN 'No' ELSE 'Yes' END AS Late,
       COUNT(*) AS Ratings, CAST(AVG(1.0 * r.Rating) AS DECIMAL(4,2)) AS AvgRating
FROM retail_logistics.DeliveryRatings r
LEFT JOIN f ON f.ShipmentID = r.ShipmentID
LEFT JOIN l ON l.ShipmentID = r.ShipmentID
GROUP BY CASE WHEN f.ShipmentID IS NULL THEN 'No' ELSE 'Yes' END, CASE WHEN l.ShipmentID IS NULL THEN 'No' ELSE 'Yes' END
ORDER BY FailedAttempt, Late''',
         note='The ratings hardly move with lateness or failed attempts: a sign that customers rate something else '
              '(or that the sample is too small to tell).',
         expect=lambda d: d['Ratings'].sum() == 69),
    dict(level=A, sub='On time', title='Late share by month and category',
         q='Pivot the late share in percent (one decimal) of delivered packages by month of the Delivered scan '
           '(rows) and category (columns).',
         sql=f'''WITH pk AS (
    {PKG}
),
d AS (
    SELECT DATEFROMPARTS(YEAR(pk.DeliveredAt), MONTH(pk.DeliveredAt), 1) AS Month, s.ShipmentCategory,
           CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1.0 ELSE 0.0 END AS Late
    FROM pk JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
    WHERE pk.DeliveredAt IS NOT NULL
)
SELECT Month, COUNT(*) AS Delivered,
       CAST(100 * AVG(CASE WHEN ShipmentCategory = 'A' THEN Late END) AS DECIMAL(5,1)) AS Standard,
       CAST(100 * AVG(CASE WHEN ShipmentCategory = 'B' THEN Late END) AS DECIMAL(5,1)) AS Express,
       CAST(100 * AVG(CASE WHEN ShipmentCategory = 'C' THEN Late END) AS DECIMAL(5,1)) AS Freight
FROM d
GROUP BY Month
ORDER BY Month'''),
    dict(level=A, sub='Costs', title='Shipments priced well above their category',
         q='Using the rated cost per shipment, list the shipments whose markup (freight / rated cost) is more than '
           '0.10 above the average markup of their category. Return reference, category, carrier, freight, rated cost '
           'and markup (two decimals), highest markup first.',
         sql=f'''WITH r AS (
    {RATED}
),
s AS (
    SELECT sh.ShipmentID, sh.ShipmentReference, sh.ShipmentCategory, sh.CarrierID, sh.FreightCharge,
           SUM(r.RatedCost) AS Rated, sh.FreightCharge / SUM(r.RatedCost) AS Markup
    FROM retail_logistics.Shipments sh JOIN r ON r.ShipmentID = sh.ShipmentID
    GROUP BY sh.ShipmentID, sh.ShipmentReference, sh.ShipmentCategory, sh.CarrierID, sh.FreightCharge
),
a AS (SELECT *, AVG(Markup) OVER (PARTITION BY ShipmentCategory) AS CatMarkup FROM s)
SELECT a.ShipmentReference, {CAT.format(c='a.ShipmentCategory')} AS Category, c.CarrierName, a.FreightCharge,
       CAST(a.Rated AS DECIMAL(10,2)) AS RatedCost, CAST(a.Markup AS DECIMAL(6,2)) AS Markup,
       CAST(a.CatMarkup AS DECIMAL(6,2)) AS CategoryMarkup
FROM a
JOIN retail_logistics.Carriers c ON c.CarrierID = a.CarrierID
WHERE a.Markup > a.CatMarkup + 0.10 AND a.ShipmentCategory <> 'C'
ORDER BY a.Markup DESC, a.ShipmentReference''',
         note='Freight (C) is left out: its markup is 2.7 to 4 times by design, so a fixed threshold says nothing '
              'there.',
         expect=lambda d: len(d) > 0),
    dict(level=A, sub='Claims', title='Claims worth more than the freight',
         q='Compare every claim with the `FreightCharge` of its shipment. Per claim type: claims, the amount claimed, '
           'the claims larger than the freight of the whole shipment, and the largest claim-to-freight ratio (two '
           'decimals).',
         sql='''SELECT c.ClaimType, COUNT(*) AS Claims, SUM(c.ClaimAmount) AS Claimed,
       SUM(CASE WHEN c.ClaimAmount > s.FreightCharge THEN 1 ELSE 0 END) AS AboveFreight,
       CAST(MAX(c.ClaimAmount / s.FreightCharge) AS DECIMAL(8,2)) AS MaxRatio
FROM retail_logistics.PackageClaims c
JOIN retail_logistics.ShipmentPackages p ON p.PackageID = c.PackageID
JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
GROUP BY c.ClaimType
ORDER BY Claimed DESC''',
         note='Claims cover the goods, not the postage, so a claim far above the freight is normal; it is why one '
              'lost or damaged parcel can wipe out the margin of many shipments.',
         expect=lambda d: d['Claims'].sum() == 30),
    dict(level=A, sub='Customers', title='Customer freight quartiles',
         q='Split the customers with shipments into four groups by freight with `NTILE(4)` (1 = highest). Per '
           'quartile: customers, freight, its share in percent (one decimal) and average shipments (two decimals).',
         sql='''WITH c AS (SELECT CustomerID, COUNT(*) AS Shipments, SUM(FreightCharge) AS Freight FROM retail_logistics.Shipments GROUP BY CustomerID),
q AS (SELECT *, NTILE(4) OVER (ORDER BY Freight DESC, CustomerID) AS Quartile FROM c)
SELECT Quartile, COUNT(*) AS Customers, SUM(Freight) AS Freight,
       CAST(100.0 * SUM(Freight) / (SELECT SUM(Freight) FROM c) AS DECIMAL(5,1)) AS SharePct,
       CAST(AVG(1.0 * Shipments) AS DECIMAL(5,2)) AS AvgShipments
FROM q
GROUP BY Quartile
ORDER BY Quartile''',
         expect=lambda d: len(d) == 4),
    dict(level=A, sub='Drivers', title='Driver experience and failed attempts',
         q='Measure each attempt\'s driver tenure in whole years at the attempt (`DATEDIFF(year, HireDate, '
           'AttemptAt)`, which counts year boundaries) and bucket it: `0-2`, `3-5`, `6-8`, `9+`. Per bucket: attempts, '
           'failed ones and the failed share in percent (one decimal).',
         sql='''WITH a AS (
    SELECT a.AttemptOutcome, DATEDIFF(year, d.HireDate, a.AttemptAt) AS Years
    FROM retail_logistics.DeliveryAttempts a JOIN retail_logistics.Drivers d ON d.DriverID = a.DriverID
)
SELECT CASE WHEN Years <= 2 THEN '0-2' WHEN Years <= 5 THEN '3-5' WHEN Years <= 8 THEN '6-8' ELSE '9+' END AS Tenure,
       COUNT(*) AS Attempts, SUM(CASE WHEN AttemptOutcome <> 'Delivered' THEN 1 ELSE 0 END) AS Failed,
       CAST(100.0 * SUM(CASE WHEN AttemptOutcome <> 'Delivered' THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS FailedPct
FROM a
GROUP BY CASE WHEN Years <= 2 THEN '0-2' WHEN Years <= 5 THEN '3-5' WHEN Years <= 8 THEN '6-8' ELSE '9+' END
ORDER BY Tenure''',
         expect=lambda d: d['Attempts'].sum() == 403),
    dict(level=A, sub='Ratings', title='When customers rate',
         q='Per rating: ratings, and the average and longest hours from the shipment\'s Closed status change to '
           '`RatedAt` (one decimal).',
         sql='''SELECT r.Rating, COUNT(*) AS Ratings,
       CAST(AVG(DATEDIFF(minute, h.ChangedAt, r.RatedAt) / 60.0) AS DECIMAL(6,1)) AS AvgHours,
       CAST(MAX(DATEDIFF(minute, h.ChangedAt, r.RatedAt) / 60.0) AS DECIMAL(6,1)) AS MaxHours
FROM retail_logistics.DeliveryRatings r
JOIN retail_logistics.ShipmentStatusHistory h ON h.ShipmentID = r.ShipmentID AND h.ToStatus = 'Closed'
GROUP BY r.Rating
ORDER BY r.Rating DESC''',
         expect=lambda d: d['Ratings'].sum() == 69),
    dict(level=A, sub='Calendar', title='Days without deliveries',
         q='Build every day of 2024 with a recursive CTE, count the Delivered scans per day, and return per month: '
           'days, days with no delivery and the busiest day\'s deliveries. (In SQL Server add '
           '`OPTION (MAXRECURSION 366)`.)',
         sql='''WITH days AS (
    SELECT CAST('2024-01-01' AS DATE) AS Day
    UNION ALL
    SELECT DATEADD(day, 1, Day) FROM days WHERE Day < '2024-12-31'
),
d AS (
    SELECT CAST(ScanTime AS DATE) AS Day, COUNT(*) AS Deliveries
    FROM retail_logistics.TrackingEvents WHERE EventStatus = 'Delivered'
    GROUP BY CAST(ScanTime AS DATE)
)
SELECT DATEFROMPARTS(YEAR(days.Day), MONTH(days.Day), 1) AS Month, COUNT(*) AS Days,
       SUM(CASE WHEN d.Deliveries IS NULL THEN 1 ELSE 0 END) AS NoDeliveries, MAX(d.Deliveries) AS Busiest
FROM days
LEFT JOIN d ON d.Day = days.Day
GROUP BY DATEFROMPARTS(YEAR(days.Day), MONTH(days.Day), 1)
ORDER BY Month''',
         expect=lambda d: len(d) == 12 and d['Days'].sum() == 366),
    dict(level=A, sub='On time', title='Promises that fall on a weekend',
         q='Find the weekday of `PromisedDate` without relying on `DATEFIRST`: 2024-01-01 is a Monday, so '
           '`DATEDIFF(day, \'2024-01-01\', PromisedDate) % 7` is 5 on Saturday and 6 on Sunday. For delivered '
           'packages: per category and weekend/weekday promise, packages and the late share in percent (one '
           'decimal).',
         sql=f'''WITH pk AS (
    {PKG}
)
SELECT {CAT.format(c='s.ShipmentCategory')} AS Category,
       CASE WHEN DATEDIFF(day, '2024-01-01', pk.PromisedDate) % 7 IN (5, 6) THEN 'Weekend' ELSE 'Weekday' END AS Promise,
       COUNT(*) AS Packages,
       CAST(100.0 * SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS LatePct
FROM pk
JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
WHERE pk.DeliveredAt IS NOT NULL
GROUP BY s.ShipmentCategory, CASE WHEN DATEDIFF(day, '2024-01-01', pk.PromisedDate) % 7 IN (5, 6) THEN 'Weekend' ELSE 'Weekday' END
ORDER BY Category, Promise''',
         expect=lambda d: d['Packages'].sum() == 363),

    # ------------------------------------------------------------------ Expert
    dict(level=E, sub='Reporting layer', title='A shipment fact view',
         q='''Create the view `retail_logistics.vw_ShipmentFacts` with **one row per shipment**: `ShipmentID`,
`ShipmentReference`, `ShipDate`, `Category`, `Status`, `CustomerName`, `CustomerRegion`, `Carrier`, `ServiceLevel`,
`OriginHub`, `DeliveryState`, `Packages`, `WeightKg`, `FreightCharge`, `RatedCost`, `LatePackages`,
`FailedAttempts`, `ClaimCount`, `ApprovedClaims`, `Rating` (NULL when not rated) and `TransitHours` (pickup of the
first package to delivery of the last; NULL when not delivered). Aggregate packages, scans, attempts and claims
before joining. Then query it: per `Category`, shipments, freight, rated cost, the margin (freight − rated cost −
approved claims), late packages, failed attempts and the average rating (two decimals).

Acceptance checks: the view has 240 rows and its `SUM(FreightCharge)` equals the `Shipments` total; the query returns
{rows} rows, and the first one is: {first}.''',
         sql=[f'''CREATE VIEW retail_logistics.vw_ShipmentFacts AS
WITH pk AS (
    {PKG}
),
r AS (
    {RATED}
),
p AS (
    SELECT pk.ShipmentID, COUNT(*) AS Packages, SUM(pk.WeightKg) AS WeightKg,
           SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) AS LatePackages,
           MIN(pk.PickedUpAt) AS FirstPickup, MAX(pk.DeliveredAt) AS LastDelivery, COUNT(pk.DeliveredAt) AS Delivered
    FROM pk GROUP BY pk.ShipmentID
),
rc AS (SELECT ShipmentID, SUM(RatedCost) AS RatedCost FROM r GROUP BY ShipmentID),
fa AS (SELECT p.ShipmentID, COUNT(*) AS FailedAttempts FROM retail_logistics.DeliveryAttempts a
       JOIN retail_logistics.ShipmentPackages p ON p.PackageID = a.PackageID
       WHERE a.AttemptOutcome <> 'Delivered' GROUP BY p.ShipmentID),
cl AS (SELECT p.ShipmentID, COUNT(*) AS ClaimCount,
              SUM(CASE WHEN c.ClaimStatus = 'Approved' THEN c.ClaimAmount ELSE 0 END) AS ApprovedClaims
       FROM retail_logistics.PackageClaims c JOIN retail_logistics.ShipmentPackages p ON p.PackageID = c.PackageID
       GROUP BY p.ShipmentID)
SELECT s.ShipmentID, s.ShipmentReference, s.ShipDate,
       CASE s.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category,
       s.Status, cu.CustomerName, cu.Region AS CustomerRegion, ca.CarrierName AS Carrier, ca.ServiceLevel,
       h.HubName AS OriginHub, ad.State AS DeliveryState, p.Packages, p.WeightKg, s.FreightCharge,
       CAST(rc.RatedCost AS DECIMAL(12,2)) AS RatedCost, p.LatePackages,
       COALESCE(fa.FailedAttempts, 0) AS FailedAttempts, COALESCE(cl.ClaimCount, 0) AS ClaimCount,
       COALESCE(cl.ApprovedClaims, 0) AS ApprovedClaims, ra.Rating,
       CASE WHEN p.Delivered = p.Packages THEN DATEDIFF(minute, p.FirstPickup, p.LastDelivery) / 60.0 END AS TransitHours
FROM retail_logistics.Shipments s
JOIN retail_logistics.Customers cu ON cu.CustomerID = s.CustomerID
JOIN retail_logistics.Carriers ca ON ca.CarrierID = s.CarrierID
JOIN retail_logistics.ShipmentDestinations d ON d.ShipmentID = s.ShipmentID
JOIN retail_logistics.Hubs h ON h.HubID = d.OriginHubID
JOIN retail_logistics.CustomerAddresses ad ON ad.AddressID = d.DeliveryAddressID
JOIN p ON p.ShipmentID = s.ShipmentID
JOIN rc ON rc.ShipmentID = s.ShipmentID
LEFT JOIN fa ON fa.ShipmentID = s.ShipmentID
LEFT JOIN cl ON cl.ShipmentID = s.ShipmentID
LEFT JOIN retail_logistics.DeliveryRatings ra ON ra.ShipmentID = s.ShipmentID''',
              '''SELECT Category, COUNT(*) AS Shipments, SUM(FreightCharge) AS Freight, SUM(RatedCost) AS RatedCost,
       SUM(FreightCharge - RatedCost - ApprovedClaims) AS Margin, SUM(LatePackages) AS LatePackages,
       SUM(FailedAttempts) AS FailedAttempts, CAST(AVG(1.0 * Rating) AS DECIMAL(4,2)) AS AvgRating
FROM retail_logistics.vw_ShipmentFacts
GROUP BY Category
ORDER BY Freight DESC'''],
         expect=lambda d: d['Shipments'].sum() == 240),
    dict(level=E, sub='Carriers', title='A carrier scorecard',
         q='''One row per carrier that delivered at least 5 packages: `CarrierName`, `ServiceLevel`, `Shipments`,
`Freight`, `Delivered` (packages), `OnTimePct` (one decimal), `FailedAttemptPct` (failed / all attempts, one
decimal), `ClaimsApproved` (amount), `AvgRating` (two decimals, NULL when not rated), `ActiveDrivers` (drivers with an
attempt) and `Drivers`. Score = `OnTimePct` − 2 × `FailedAttemptPct` − `ClaimsApproved` / 50, and return the ten
lowest scores (the carriers to review first). Aggregate each source separately.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql=f'''WITH pk AS (
    {PKG}
),
s AS (SELECT CarrierID, COUNT(*) AS Shipments, SUM(FreightCharge) AS Freight FROM retail_logistics.Shipments GROUP BY CarrierID),
d AS (
    SELECT sh.CarrierID, COUNT(*) AS Delivered,
           100.0 * SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) <= pk.PromisedDate THEN 1 ELSE 0 END) / COUNT(*) AS OnTimePct
    FROM pk JOIN retail_logistics.Shipments sh ON sh.ShipmentID = pk.ShipmentID
    WHERE pk.DeliveredAt IS NOT NULL GROUP BY sh.CarrierID
),
a AS (
    SELECT dr.CarrierID, 100.0 * SUM(CASE WHEN a.AttemptOutcome <> 'Delivered' THEN 1 ELSE 0 END) / COUNT(*) AS FailedAttemptPct,
           COUNT(DISTINCT a.DriverID) AS ActiveDrivers
    FROM retail_logistics.DeliveryAttempts a JOIN retail_logistics.Drivers dr ON dr.DriverID = a.DriverID
    GROUP BY dr.CarrierID
),
c AS (
    SELECT sh.CarrierID, SUM(CASE WHEN c.ClaimStatus = 'Approved' THEN c.ClaimAmount ELSE 0 END) AS ClaimsApproved
    FROM retail_logistics.PackageClaims c
    JOIN retail_logistics.ShipmentPackages p ON p.PackageID = c.PackageID
    JOIN retail_logistics.Shipments sh ON sh.ShipmentID = p.ShipmentID
    GROUP BY sh.CarrierID
),
r AS (SELECT sh.CarrierID, AVG(1.0 * r.Rating) AS AvgRating FROM retail_logistics.DeliveryRatings r
      JOIN retail_logistics.Shipments sh ON sh.ShipmentID = r.ShipmentID GROUP BY sh.CarrierID),
dv AS (SELECT CarrierID, COUNT(*) AS Drivers FROM retail_logistics.Drivers GROUP BY CarrierID),
card AS (
    SELECT cr.CarrierName, cr.ServiceLevel, s.Shipments, s.Freight, d.Delivered, CAST(d.OnTimePct AS DECIMAL(5,1)) AS OnTimePct,
           CAST(COALESCE(a.FailedAttemptPct, 0) AS DECIMAL(5,1)) AS FailedAttemptPct,
           COALESCE(c.ClaimsApproved, 0) AS ClaimsApproved, CAST(r.AvgRating AS DECIMAL(4,2)) AS AvgRating,
           COALESCE(a.ActiveDrivers, 0) AS ActiveDrivers, dv.Drivers,
           CAST(d.OnTimePct - 2 * COALESCE(a.FailedAttemptPct, 0) - COALESCE(c.ClaimsApproved, 0) / 50 AS DECIMAL(6,2)) AS Score
    FROM retail_logistics.Carriers cr
    JOIN s ON s.CarrierID = cr.CarrierID
    JOIN d ON d.CarrierID = cr.CarrierID
    LEFT JOIN a ON a.CarrierID = cr.CarrierID
    LEFT JOIN c ON c.CarrierID = cr.CarrierID
    LEFT JOIN r ON r.CarrierID = cr.CarrierID
    JOIN dv ON dv.CarrierID = cr.CarrierID
    WHERE d.Delivered >= 5
)
SELECT *
FROM card
ORDER BY Score, CarrierName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY''',
         expect=lambda d: len(d) == 10),
    dict(level=E, sub='Customers', title='Customer 360',
         q='''Create the view `retail_logistics.vw_Customer360` with **one row per customer** (all 100):
`CustomerCode`, `CustomerName`, `Region`, `DeliveryState`, `HasBilling`, `Shipments`, `Packages`, `Freight`,
`OpenShipments` (Open or Pending), `LatePackages`, `Claims`, `ClaimedAmount`, `Ratings`, `AvgRating` (two decimals),
`FirstShipment` and `LastShipment`. Then query it: per `Region`, customers, those without shipments, freight, the
late share of their delivered packages in percent (one decimal) and the claims.

Acceptance checks: the view has 100 rows; the query returns {rows} rows, and the first one is: {first}.''',
         sql=[f'''CREATE VIEW retail_logistics.vw_Customer360 AS
WITH pk AS (
    {PKG}
),
s AS (
    SELECT CustomerID, COUNT(*) AS Shipments, SUM(DeclaredPackages) AS Packages, SUM(FreightCharge) AS Freight,
           SUM(CASE WHEN Status IN ('Open', 'Pending') THEN 1 ELSE 0 END) AS OpenShipments,
           MIN(ShipDate) AS FirstShipment, MAX(ShipDate) AS LastShipment
    FROM retail_logistics.Shipments GROUP BY CustomerID
),
l AS (
    SELECT sh.CustomerID, COUNT(pk.DeliveredAt) AS DeliveredPackages,
           SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) AS LatePackages
    FROM pk JOIN retail_logistics.Shipments sh ON sh.ShipmentID = pk.ShipmentID GROUP BY sh.CustomerID
),
c AS (
    SELECT sh.CustomerID, COUNT(*) AS Claims, SUM(c.ClaimAmount) AS ClaimedAmount
    FROM retail_logistics.PackageClaims c
    JOIN retail_logistics.ShipmentPackages p ON p.PackageID = c.PackageID
    JOIN retail_logistics.Shipments sh ON sh.ShipmentID = p.ShipmentID
    GROUP BY sh.CustomerID
),
r AS (SELECT sh.CustomerID, COUNT(*) AS Ratings, AVG(1.0 * r.Rating) AS AvgRating FROM retail_logistics.DeliveryRatings r
      JOIN retail_logistics.Shipments sh ON sh.ShipmentID = r.ShipmentID GROUP BY sh.CustomerID)
SELECT cu.CustomerCode, cu.CustomerName, cu.Region, a.State AS DeliveryState,
       CASE WHEN EXISTS (SELECT 1 FROM retail_logistics.CustomerAddresses b WHERE b.CustomerID = cu.CustomerID AND b.AddressType = 'Billing')
            THEN 1 ELSE 0 END AS HasBilling,
       COALESCE(s.Shipments, 0) AS Shipments, COALESCE(s.Packages, 0) AS Packages, COALESCE(s.Freight, 0) AS Freight,
       COALESCE(s.OpenShipments, 0) AS OpenShipments, COALESCE(l.DeliveredPackages, 0) AS DeliveredPackages,
       COALESCE(l.LatePackages, 0) AS LatePackages, COALESCE(c.Claims, 0) AS Claims,
       COALESCE(c.ClaimedAmount, 0) AS ClaimedAmount, COALESCE(r.Ratings, 0) AS Ratings,
       CAST(r.AvgRating AS DECIMAL(4,2)) AS AvgRating, s.FirstShipment, s.LastShipment
FROM retail_logistics.Customers cu
JOIN retail_logistics.CustomerAddresses a ON a.CustomerID = cu.CustomerID AND a.IsPrimary = 1
LEFT JOIN s ON s.CustomerID = cu.CustomerID
LEFT JOIN l ON l.CustomerID = cu.CustomerID
LEFT JOIN c ON c.CustomerID = cu.CustomerID
LEFT JOIN r ON r.CustomerID = cu.CustomerID''',
              '''SELECT Region, COUNT(*) AS Customers, SUM(CASE WHEN Shipments = 0 THEN 1 ELSE 0 END) AS NoShipments,
       SUM(Freight) AS Freight,
       CAST(100.0 * SUM(LatePackages) / NULLIF(SUM(DeliveredPackages), 0) AS DECIMAL(5,1)) AS LatePct,
       SUM(Claims) AS Claims
FROM retail_logistics.vw_Customer360
GROUP BY Region
ORDER BY Freight DESC'''],
         expect=lambda d: d['Customers'].sum() == 100),
    dict(level=E, sub='Network', title='A hub scorecard',
         q='''One row per hub (all 50): `HubName`, `HubType`, `Region`, `Pickups` (packages picked up there),
`SortScans` (InTransit scans there), `PackagesThrough` (distinct packages scanned there), `LateThrough` (of those,
packages later delivered late), `LatePct` (one decimal, NULL when none delivered) and `Claims` (claims on packages
scanned there). Flag it `Review` when its late share is at least 35% with 10 or more delivered packages through it,
else `OK`. Return the flagged hubs, highest late share first.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql=f'''WITH pk AS (
    {PKG}
),
sc AS (
    SELECT h.HubID, t.PackageID, t.EventStatus
    FROM retail_logistics.TrackingEvents t JOIN retail_logistics.Hubs h ON h.HubName = t.LocationName
),
hp AS (
    SELECT sc.HubID, COUNT(DISTINCT sc.PackageID) AS PackagesThrough,
           SUM(CASE WHEN sc.EventStatus = 'PickedUp' THEN 1 ELSE 0 END) AS Pickups,
           SUM(CASE WHEN sc.EventStatus = 'InTransit' THEN 1 ELSE 0 END) AS SortScans
    FROM sc GROUP BY sc.HubID
),
hl AS (
    SELECT x.HubID, COUNT(pk.DeliveredAt) AS DeliveredThrough,
           SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) AS LateThrough
    FROM (SELECT DISTINCT HubID, PackageID FROM sc) x JOIN pk ON pk.PackageID = x.PackageID
    GROUP BY x.HubID
),
hc AS (
    SELECT x.HubID, COUNT(*) AS Claims
    FROM (SELECT DISTINCT HubID, PackageID FROM sc) x JOIN retail_logistics.PackageClaims c ON c.PackageID = x.PackageID
    GROUP BY x.HubID
),
card AS (
    SELECT h.HubName, h.HubType, h.Region, COALESCE(hp.Pickups, 0) AS Pickups, COALESCE(hp.SortScans, 0) AS SortScans,
           COALESCE(hp.PackagesThrough, 0) AS PackagesThrough, COALESCE(hl.LateThrough, 0) AS LateThrough,
           CAST(100.0 * hl.LateThrough / NULLIF(hl.DeliveredThrough, 0) AS DECIMAL(5,1)) AS LatePct,
           COALESCE(hc.Claims, 0) AS Claims,
           CASE WHEN hl.DeliveredThrough >= 10 AND 100.0 * hl.LateThrough / hl.DeliveredThrough >= 35 THEN 'Review' ELSE 'OK' END AS Flag
    FROM retail_logistics.Hubs h
    LEFT JOIN hp ON hp.HubID = h.HubID
    LEFT JOIN hl ON hl.HubID = h.HubID
    LEFT JOIN hc ON hc.HubID = h.HubID
)
SELECT *
FROM card
WHERE Flag = 'Review'
ORDER BY LatePct DESC, HubName''',
         expect=lambda d: len(d) > 0),
    dict(level=E, sub='Margin', title='Carrier bills against the rate card',
         q='''The carriers bill the Closed shipments at their `FreightCharge`. Finance wants, per month, how far the
bills sit above what the rate card says those shipments should cost: `Billed` (carrier invoices), `RatedCost` (rated
cost of the Closed shipments shipped that month), `ClaimsPaid` (approved claims by claim month, which the carriers
pay back), `Gap` (billed − rated cost − claims paid) and `GapPct` (gap / billed, one decimal), plus the running gap
with `SUM() OVER`. Build the month list from all three sources.

Acceptance checks: {rows} rows; the first is {first}.''',
         sql=f'''WITH r AS (
    {RATED}
),
b AS (SELECT InvoiceMonth AS Month, SUM(InvoiceAmount) AS Billed FROM retail_logistics.CarrierInvoices GROUP BY InvoiceMonth),
rc AS (
    SELECT DATEFROMPARTS(YEAR(s.ShipDate), MONTH(s.ShipDate), 1) AS Month, SUM(r.RatedCost) AS RatedCost
    FROM r JOIN retail_logistics.Shipments s ON s.ShipmentID = r.ShipmentID
    WHERE s.Status = 'Closed'
    GROUP BY DATEFROMPARTS(YEAR(s.ShipDate), MONTH(s.ShipDate), 1)
),
c AS (
    SELECT DATEFROMPARTS(YEAR(ClaimDate), MONTH(ClaimDate), 1) AS Month, SUM(ClaimAmount) AS ClaimsPaid
    FROM retail_logistics.PackageClaims WHERE ClaimStatus = 'Approved'
    GROUP BY DATEFROMPARTS(YEAR(ClaimDate), MONTH(ClaimDate), 1)
),
m AS (SELECT Month FROM b UNION SELECT Month FROM rc UNION SELECT Month FROM c),
j AS (
    SELECT m.Month, COALESCE(b.Billed, 0) AS Billed, CAST(COALESCE(rc.RatedCost, 0) AS DECIMAL(12,2)) AS RatedCost,
           COALESCE(c.ClaimsPaid, 0) AS ClaimsPaid
    FROM m LEFT JOIN b ON b.Month = m.Month LEFT JOIN rc ON rc.Month = m.Month LEFT JOIN c ON c.Month = m.Month
)
SELECT Month, Billed, RatedCost, ClaimsPaid, Billed - RatedCost - ClaimsPaid AS Gap,
       CAST(100.0 * (Billed - RatedCost - ClaimsPaid) / NULLIF(Billed, 0) AS DECIMAL(6,1)) AS GapPct,
       SUM(Billed - RatedCost - ClaimsPaid) OVER (ORDER BY Month) AS RunningGap
FROM j
ORDER BY Month'''),
]
