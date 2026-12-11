# Maple & Main Distribution: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### RETAIL_LOGISTICS-FULL-B01: Carriers, fleets and drivers

*Carriers*

Per `ServiceLevel`: carriers, vehicles, total fleet capacity in kg and drivers. Count vehicles and drivers per carrier first so the two do not multiply each other.

**Reference answer**

```sql
WITH v AS (SELECT CarrierID, COUNT(*) AS Vehicles, SUM(CapacityKg) AS CapacityKg FROM retail_logistics.Vehicles GROUP BY CarrierID),
d AS (SELECT CarrierID, COUNT(*) AS Drivers FROM retail_logistics.Drivers GROUP BY CarrierID)
SELECT c.ServiceLevel, COUNT(*) AS Carriers, SUM(v.Vehicles) AS Vehicles, SUM(v.CapacityKg) AS CapacityKg, SUM(d.Drivers) AS Drivers
FROM retail_logistics.Carriers c
LEFT JOIN v ON v.CarrierID = c.CarrierID
LEFT JOIN d ON d.CarrierID = c.CarrierID
GROUP BY c.ServiceLevel
ORDER BY Carriers DESC;
```

**Result on the full data:** 3 rows:

| ServiceLevel | Carriers | Vehicles | CapacityKg | Drivers |
|---|---|---|---|---|
| Freight | 25 | 75 | 572500 | 75 |
| Ground | 20 | 60 | 458000 | 60 |
| Express | 5 | 15 | 114500 | 15 |

### RETAIL_LOGISTICS-FULL-B02: Hubs by type and region

*Network*

Count the hubs per `Region` and `HubType`, with the number of states.

**Reference answer**

```sql
SELECT Region, HubType, COUNT(*) AS Hubs, COUNT(DISTINCT State) AS States
FROM retail_logistics.Hubs
GROUP BY Region, HubType
ORDER BY Region, HubType;
```

**Result on the full data:** 8 rows; the first 5:

| Region | HubType | Hubs | States |
|---|---|---|---|
| East | Pickup | 4 | 4 |
| East | Sort | 4 | 4 |
| North | Pickup | 6 | 6 |
| North | Sort | 6 | 6 |
| South | Pickup | 9 | 6 |

### RETAIL_LOGISTICS-FULL-B03: Shipments by status and category

*Shipments*

Count the shipments, declared packages and total `FreightCharge` per `Status` and category, with the category shown as Standard (A), Express (B) or Freight (C).

**Reference answer**

```sql
SELECT Status, CASE ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category, COUNT(*) AS Shipments,
       SUM(DeclaredPackages) AS Packages, SUM(FreightCharge) AS Freight
FROM retail_logistics.Shipments
GROUP BY Status, ShipmentCategory
ORDER BY Status, Category;
```

**Result on the full data:** 9 rows; the first 5:

| Status | Category | Shipments | Packages | Freight |
|---|---|---|---|---|
| Closed | Express | 16 | 29 | 714.06 |
| Closed | Freight | 107 | 182 | 18885.69 |
| Closed | Standard | 81 | 152 | 2251.41 |
| Open | Express | 5 | 11 | 280.71 |
| Open | Freight | 8 | 13 | 1251.56 |

### RETAIL_LOGISTICS-FULL-B04: Packages by weight band

*Packages*

Put the packages into the rate-card bands `0-10 kg`, `10-30 kg` and `30+ kg` (from inclusive, to exclusive): packages, total weight and the heaviest package.

**Reference answer**

```sql
SELECT CASE WHEN WeightKg < 10 THEN '0-10 kg' WHEN WeightKg < 30 THEN '10-30 kg' ELSE '30+ kg' END AS Band,
       COUNT(*) AS Packages, SUM(WeightKg) AS TotalKg, MAX(WeightKg) AS Heaviest
FROM retail_logistics.ShipmentPackages
GROUP BY CASE WHEN WeightKg < 10 THEN '0-10 kg' WHEN WeightKg < 30 THEN '10-30 kg' ELSE '30+ kg' END
ORDER BY MIN(WeightKg);
```

**Result on the full data:** 3 rows:

| Band | Packages | TotalKg | Heaviest |
|---|---|---|---|
| 0-10 kg | 191 | 992.44 | 9.97 |
| 10-30 kg | 69 | 1209.38 | 29.26 |
| 30+ kg | 167 | 9666.29 | 89.94 |

### RETAIL_LOGISTICS-FULL-B05: Scans by status

*Tracking*

Per `EventStatus` in `TrackingEvents`: scans, distinct packages, and the first and last `ScanTime`.

**Reference answer**

```sql
SELECT EventStatus, COUNT(*) AS Scans, COUNT(DISTINCT PackageID) AS Packages, MIN(ScanTime) AS First, MAX(ScanTime) AS Last
FROM retail_logistics.TrackingEvents
GROUP BY EventStatus
ORDER BY Scans DESC;
```

**Result on the full data:** 3 rows:

| EventStatus | Scans | Packages | First | Last |
|---|---|---|---|---|
| PickedUp | 427 | 427 | 2024-01-01 15:56:28 | 2024-12-31 16:45:42 |
| InTransit | 404 | 404 | 2024-01-01 22:56:28 | 2024-12-12 20:55:37 |
| Delivered | 363 | 363 | 2024-01-04 14:56:28 | 2024-11-09 12:25:42 |

### RETAIL_LOGISTICS-FULL-B06: Doorstep attempts

*Deliveries*

Per `AttemptOutcome`: attempts, packages and drivers involved.

**Reference answer**

```sql
SELECT AttemptOutcome, COUNT(*) AS Attempts, COUNT(DISTINCT PackageID) AS Packages, COUNT(DISTINCT DriverID) AS Drivers
FROM retail_logistics.DeliveryAttempts
GROUP BY AttemptOutcome
ORDER BY Attempts DESC;
```

**Result on the full data:** 3 rows:

| AttemptOutcome | Attempts | Packages | Drivers |
|---|---|---|---|
| Delivered | 363 | 363 | 127 |
| CustomerAbsent | 22 | 22 | 21 |
| NoAccess | 18 | 18 | 18 |

### RETAIL_LOGISTICS-FULL-B07: Claims by type and status

*Claims*

Per `ClaimType` and `ClaimStatus`: claims and total `ClaimAmount`.

**Reference answer**

```sql
SELECT ClaimType, ClaimStatus, COUNT(*) AS Claims, SUM(ClaimAmount) AS Amount
FROM retail_logistics.PackageClaims
GROUP BY ClaimType, ClaimStatus
ORDER BY ClaimType, ClaimStatus;
```

**Result on the full data:** 7 rows; the first 5:

| ClaimType | ClaimStatus | Claims | Amount |
|---|---|---|---|
| Damaged | Approved | 12 | 3151.01 |
| Damaged | Open | 5 | 1644.02 |
| Damaged | Rejected | 4 | 1543.82 |
| Late | Approved | 3 | 69.20 |
| Late | Rejected | 1 | 34.65 |

### RETAIL_LOGISTICS-FULL-B08: Rating distribution

*Ratings*

Per `Rating` with its `RatingComment`: ratings and their share of all ratings in percent (one decimal).

**Reference answer**

```sql
SELECT Rating, RatingComment, COUNT(*) AS Ratings,
       CAST(100.0 * COUNT(*) / (SELECT COUNT(*) FROM retail_logistics.DeliveryRatings) AS DECIMAL(5,1)) AS SharePct
FROM retail_logistics.DeliveryRatings
GROUP BY Rating, RatingComment
ORDER BY Rating DESC;
```

**Result on the full data:** 5 rows:

| Rating | RatingComment | Ratings | SharePct |
|---|---|---|---|
| 5 | Arrived early, great service | 28 | 40.6 |
| 4 | On time, no issues | 20 | 29 |
| 3 | Fine | 11 | 15.9 |
| 2 | Box was dented | 6 | 8.7 |
| 1 | Very late | 4 | 5.8 |

### RETAIL_LOGISTICS-FULL-B09: The rate card

*Rates*

Per weight band of `CarrierRates`: carriers, and the lowest and highest `BaseCharge` and `PerKgCharge`.

**Reference answer**

```sql
SELECT WeightFromKg, WeightToKg, COUNT(*) AS Carriers, MIN(BaseCharge) AS MinBase, MAX(BaseCharge) AS MaxBase,
       MIN(PerKgCharge) AS MinPerKg, MAX(PerKgCharge) AS MaxPerKg
FROM retail_logistics.CarrierRates
GROUP BY WeightFromKg, WeightToKg
ORDER BY WeightFromKg;
```

**Result on the full data:** 3 rows:

| WeightFromKg | WeightToKg | Carriers | MinBase | MaxBase | MinPerKg | MaxPerKg |
|---|---|---|---|---|---|---|
| 0 | 10 | 50 | 5.20 | 10.40 | 0.72 | 1.44 |
| 10 | 30 | 50 | 7.20 | 14.40 | 0.60 | 1.20 |
| 30 | 1000 | 50 | 11.20 | 22.40 | 0.48 | 0.96 |

### RETAIL_LOGISTICS-FULL-B10: Shipments per month

*Shipments*

Per month of `ShipDate` (its first day, with `DATEFROMPARTS`): shipments, packages and freight.

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1) AS Month, COUNT(*) AS Shipments,
       SUM(DeclaredPackages) AS Packages, SUM(FreightCharge) AS Freight
FROM retail_logistics.Shipments
GROUP BY DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1)
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Shipments | Packages | Freight |
|---|---|---|---|
| 2024-01-01 | 21 | 40 | 2677.66 |
| 2024-02-01 | 19 | 35 | 2548.06 |
| 2024-03-01 | 20 | 39 | 2584.66 |
| 2024-04-01 | 20 | 32 | 1268.38 |
| 2024-05-01 | 20 | 33 | 2248.07 |

### RETAIL_LOGISTICS-FULL-B11: Addresses per region

*Customers*

Per customer `Region`: customers, how many also have a Billing address and the distinct states of their Delivery address.

**Reference answer**

```sql
SELECT c.Region, COUNT(*) AS Customers,
       SUM(CASE WHEN b.AddressID IS NOT NULL THEN 1 ELSE 0 END) AS WithBilling,
       COUNT(DISTINCT d.State) AS States
FROM retail_logistics.Customers c
JOIN retail_logistics.CustomerAddresses d ON d.CustomerID = c.CustomerID AND d.IsPrimary = 1
LEFT JOIN retail_logistics.CustomerAddresses b ON b.CustomerID = c.CustomerID AND b.AddressType = 'Billing'
GROUP BY c.Region
ORDER BY Customers DESC;
```

**Result on the full data:** 4 rows:

| Region | Customers | WithBilling | States |
|---|---|---|---|
| South | 36 | 8 | 6 |
| North | 24 | 5 | 6 |
| West | 24 | 8 | 6 |
| East | 16 | 7 | 4 |

### RETAIL_LOGISTICS-FULL-B12: Drivers by hire year

*Drivers*

Count the drivers per year of `HireDate`, with the number of carriers they work for.

**Reference answer**

```sql
SELECT YEAR(HireDate) AS HireYear, COUNT(*) AS Drivers, COUNT(DISTINCT CarrierID) AS Carriers
FROM retail_logistics.Drivers
GROUP BY YEAR(HireDate)
ORDER BY HireYear;
```

**Result on the full data:** 12 rows; the first 5:

| HireYear | Drivers | Carriers |
|---|---|---|
| 2012 | 11 | 11 |
| 2013 | 10 | 10 |
| 2014 | 11 | 10 |
| 2015 | 14 | 14 |
| 2016 | 20 | 16 |

### RETAIL_LOGISTICS-FULL-B13: Carrier invoices per month

*Billing*

Per `InvoiceMonth`: invoices, shipments billed and the amount.

**Reference answer**

```sql
SELECT InvoiceMonth, COUNT(*) AS Invoices, SUM(ShipmentCount) AS Shipments, SUM(InvoiceAmount) AS Amount
FROM retail_logistics.CarrierInvoices
GROUP BY InvoiceMonth
ORDER BY InvoiceMonth;
```

**Result on the full data:** 11 rows; the first 5:

| InvoiceMonth | Invoices | Shipments | Amount |
|---|---|---|---|
| 2024-01-01 | 16 | 21 | 2677.66 |
| 2024-02-01 | 17 | 19 | 2548.06 |
| 2024-03-01 | 17 | 20 | 2584.66 |
| 2024-04-01 | 17 | 20 | 1268.38 |
| 2024-05-01 | 15 | 20 | 2248.07 |

### RETAIL_LOGISTICS-FULL-B14: Workflow transitions

*Status history*

Count the rows of `ShipmentStatusHistory` per transition (`FromStatus` → `ToStatus`, `(new)` when the from-status is NULL), with the first and last `ChangedAt`.

**Reference answer**

```sql
SELECT CONCAT(COALESCE(FromStatus, '(new)'), ' -> ', ToStatus) AS Transition, COUNT(*) AS Changes,
       MIN(ChangedAt) AS First, MAX(ChangedAt) AS Last
FROM retail_logistics.ShipmentStatusHistory
GROUP BY COALESCE(FromStatus, '(new)'), ToStatus
ORDER BY Changes DESC;
```

**Result on the full data:** 3 rows:

| Transition | Changes | First | Last |
|---|---|---|---|
| (new) -> Pending | 240 | 2024-01-01 14:56:28 | 2024-12-31 15:45:42 |
| Pending -> Open | 228 | 2024-01-01 22:56:28 | 2024-12-12 20:55:37 |
| Open -> Closed | 204 | 2024-01-04 14:56:28 | 2024-11-09 12:25:42 |

### RETAIL_LOGISTICS-FULL-B15: Busiest pickup stations

*Network*

From `ShipmentDestinations`: shipments per origin hub. Return the ten busiest with their city and region.

**Reference answer**

```sql
SELECT h.HubName, h.City, h.Region, COUNT(*) AS Shipments
FROM retail_logistics.ShipmentDestinations d
JOIN retail_logistics.Hubs h ON h.HubID = d.OriginHubID
GROUP BY h.HubName, h.City, h.Region
ORDER BY Shipments DESC, h.HubName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| HubName | City | Region | Shipments |
|---|---|---|---|
| Denver pickup station | Denver | West | 18 |
| Seattle pickup station | Seattle | West | 18 |
| Austin pickup station | Austin | South | 13 |
| Detroit pickup station | Detroit | North | 12 |
| Madison pickup station | Madison | North | 12 |

## Intermediate

### RETAIL_LOGISTICS-FULL-I01: Declared packages against package rows

*Reconciliation*

Count the package rows per shipment first, then compare with `DeclaredPackages`. Per `Status`: shipments, declared, rows, mismatches and the total weight.

**Reference answer**

```sql
WITH p AS (SELECT ShipmentID, COUNT(*) AS Rows_, SUM(WeightKg) AS Kg FROM retail_logistics.ShipmentPackages GROUP BY ShipmentID)
SELECT s.Status, COUNT(*) AS Shipments, SUM(s.DeclaredPackages) AS Declared, SUM(p.Rows_) AS PackageRows,
       SUM(CASE WHEN s.DeclaredPackages <> p.Rows_ THEN 1 ELSE 0 END) AS Mismatches, SUM(p.Kg) AS Kg
FROM retail_logistics.Shipments s
JOIN p ON p.ShipmentID = s.ShipmentID
GROUP BY s.Status
ORDER BY Shipments DESC;
```

**Result on the full data:** 3 rows:

| Status | Shipments | Declared | PackageRows | Mismatches | Kg |
|---|---|---|---|---|---|
| Closed | 204 | 363 | 363 | 0 | 10367.90 |
| Open | 24 | 41 | 41 | 0 | 752.67 |
| Pending | 12 | 23 | 23 | 0 | 747.54 |

### RETAIL_LOGISTICS-FULL-I02: The latest scan of every package

*Tracking*

Use `ROW_NUMBER` to keep only the latest scan of each package, then count the packages per shipment `Status` and latest scan status.

**Reference answer**

```sql
WITH last AS (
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
ORDER BY s.Status, LatestScan;
```

**Result on the full data:** 3 rows:

| Status | LatestScan | Packages |
|---|---|---|
| Closed | Delivered | 363 |
| Open | InTransit | 41 |
| Pending | PickedUp | 23 |

### RETAIL_LOGISTICS-FULL-I03: Late packages by category

*On time*

A package is late when its Delivered scan falls on a day after `PromisedDate`. Per category: delivered packages, late ones and the late share in percent (one decimal), and the promised days after ship date.

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
)
SELECT CASE s.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category, COUNT(*) AS Delivered,
       SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) AS Late,
       CAST(100.0 * SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS LatePct,
       MAX(DATEDIFF(day, s.ShipDate, pk.PromisedDate)) AS PromisedDays
FROM pk
JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
WHERE pk.DeliveredAt IS NOT NULL
GROUP BY s.ShipmentCategory
ORDER BY LatePct DESC;
```

**Result on the full data:** 3 rows:

| Category | Delivered | Late | LatePct | PromisedDays |
|---|---|---|---|---|
| Freight | 182 | 59 | 32.4 | 4 |
| Standard | 152 | 41 | 27 | 4 |
| Express | 29 | 0 | 0 | 1 |

### RETAIL_LOGISTICS-FULL-I04: Transit time by category

*On time*

For delivered packages: per category, the average, shortest and longest hours from the PickedUp scan to the Delivered scan (one decimal).

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
)
SELECT CASE s.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category, COUNT(*) AS Packages,
       CAST(AVG(DATEDIFF(minute, pk.PickedUpAt, pk.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS AvgHours,
       CAST(MIN(DATEDIFF(minute, pk.PickedUpAt, pk.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS MinHours,
       CAST(MAX(DATEDIFF(minute, pk.PickedUpAt, pk.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS MaxHours
FROM pk
JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
WHERE pk.DeliveredAt IS NOT NULL
GROUP BY s.ShipmentCategory
ORDER BY AvgHours;
```

**Result on the full data:** 3 rows:

| Category | Packages | AvgHours | MinHours | MaxHours |
|---|---|---|---|---|
| Express | 29 | 23 | 23 | 23 |
| Standard | 152 | 74.8 | 47 | 119 |
| Freight | 182 | 79.6 | 47 | 119 |

### RETAIL_LOGISTICS-FULL-I05: Freight charged against rated cost

*Costs*

Rate every package with its carrier's rate band (`BaseCharge + PerKgCharge × WeightKg`), sum it per shipment, and compare with `FreightCharge`. Per category: shipments, freight, rated cost and the markup (freight / rated cost, two decimals).

**Reference answer**

```sql
WITH r AS (
    SELECT p.PackageID, p.ShipmentID, r.BaseCharge + r.PerKgCharge * p.WeightKg AS RatedCost
    FROM retail_logistics.ShipmentPackages p
    JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
    JOIN retail_logistics.CarrierRates r ON r.CarrierID = s.CarrierID
         AND p.WeightKg >= r.WeightFromKg AND p.WeightKg < r.WeightToKg
),
s AS (SELECT ShipmentID, SUM(RatedCost) AS Rated FROM r GROUP BY ShipmentID)
SELECT CASE sh.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category, COUNT(*) AS Shipments, SUM(sh.FreightCharge) AS Freight,
       CAST(SUM(s.Rated) AS DECIMAL(12,2)) AS RatedCost,
       CAST(SUM(sh.FreightCharge) / SUM(s.Rated) AS DECIMAL(6,2)) AS Markup
FROM retail_logistics.Shipments sh
JOIN s ON s.ShipmentID = sh.ShipmentID
GROUP BY sh.ShipmentCategory
ORDER BY Markup DESC;
```

**Result on the full data:** 3 rows:

| Category | Shipments | Freight | RatedCost | Markup |
|---|---|---|---|---|
| Freight | 122 | 21568.13 | 7358.81 | 2.93 |
| Express | 22 | 1052.06 | 815.66 | 1.29 |
| Standard | 96 | 2597.22 | 2092.20 | 1.24 |

### RETAIL_LOGISTICS-FULL-I06: Reconciling the carrier invoices

*Billing*

Rebuild the invoices from the Closed shipments (count and `FreightCharge` per carrier and ship month) and match them to `CarrierInvoices`. Per invoice month: invoices, the amount billed, the amount rebuilt and the invoices that do not match.

**Reference answer**

```sql
WITH c AS (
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
ORDER BY i.InvoiceMonth;
```

**Result on the full data:** 11 rows; the first 5:

| InvoiceMonth | Invoices | Billed | Rebuilt | Mismatches |
|---|---|---|---|---|
| 2024-01-01 | 16 | 2677.66 | 2677.66 | 0 |
| 2024-02-01 | 17 | 2548.06 | 2548.06 | 0 |
| 2024-03-01 | 17 | 2584.66 | 2584.66 | 0 |
| 2024-04-01 | 17 | 1268.38 | 1268.38 | 0 |
| 2024-05-01 | 15 | 2248.07 | 2248.07 | 0 |

### RETAIL_LOGISTICS-FULL-I07: Failed attempts and redelivery

*Deliveries*

Join each failed attempt to the Delivered attempt of the same package. Per failed outcome: attempts, those redelivered the next day, and those redelivered by the same driver.

**Reference answer**

```sql
SELECT f.AttemptOutcome, COUNT(*) AS Failed,
       SUM(CASE WHEN DATEDIFF(day, f.AttemptAt, d.AttemptAt) = 1 THEN 1 ELSE 0 END) AS NextDay,
       SUM(CASE WHEN f.DriverID = d.DriverID THEN 1 ELSE 0 END) AS SameDriver
FROM retail_logistics.DeliveryAttempts f
JOIN retail_logistics.DeliveryAttempts d ON d.PackageID = f.PackageID AND d.AttemptOutcome = 'Delivered'
WHERE f.AttemptOutcome <> 'Delivered'
GROUP BY f.AttemptOutcome
ORDER BY Failed DESC;
```

**Result on the full data:** 2 rows:

| AttemptOutcome | Failed | NextDay | SameDriver |
|---|---|---|---|
| CustomerAbsent | 22 | 22 | 11 |
| NoAccess | 18 | 18 | 9 |

### RETAIL_LOGISTICS-FULL-I08: Claims per carrier

*Claims*

Per carrier with claims: claims, the amount claimed, the amount approved and the packages it carried. Count the packages per carrier separately. Return the ten with the most claimed.

**Reference answer**

```sql
WITH pk AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| CarrierName | ServiceLevel | Claims | Claimed | Approved | Packages |
|---|---|---|---|---|---|
| Silver Birch Freight Lines | Freight | 4 | 2381.09 | 1255.55 | 16 |
| Cedar Grove Freight Lines | Freight | 1 | 988.26 | 0 | 11 |
| Birch Hollow Freight Lines | Freight | 2 | 968.12 | 968.12 | 7 |
| Aspen Crest Freight Lines | Freight | 2 | 782.90 | 280.43 | 14 |
| Stonebridge Freight Lines | Freight | 1 | 552.30 | 552.30 | 5 |

### RETAIL_LOGISTICS-FULL-I09: Shipments that cross regions

*Network*

Compare the region of the origin pickup station with the customer's region. Per customer region: shipments, those picked up in the same region and the share in percent (one decimal).

**Reference answer**

```sql
SELECT c.Region, COUNT(*) AS Shipments,
       SUM(CASE WHEN h.Region = c.Region THEN 1 ELSE 0 END) AS SameRegion,
       CAST(100.0 * SUM(CASE WHEN h.Region = c.Region THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS SharePct
FROM retail_logistics.ShipmentDestinations d
JOIN retail_logistics.Shipments s ON s.ShipmentID = d.ShipmentID
JOIN retail_logistics.Customers c ON c.CustomerID = s.CustomerID
JOIN retail_logistics.Hubs h ON h.HubID = d.OriginHubID
GROUP BY c.Region
ORDER BY SharePct DESC;
```

**Result on the full data:** 4 rows:

| Region | Shipments | SameRegion | SharePct |
|---|---|---|---|
| South | 87 | 21 | 24.1 |
| North | 64 | 13 | 20.3 |
| West | 54 | 8 | 14.8 |
| East | 35 | 3 | 8.6 |

### RETAIL_LOGISTICS-FULL-I10: Ratings by category

*Ratings*

Per category: rated shipments, the average rating (two decimals), and the 1- and 2-star ratings.

**Reference answer**

```sql
SELECT CASE s.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category, COUNT(*) AS Ratings,
       CAST(AVG(1.0 * r.Rating) AS DECIMAL(4,2)) AS AvgRating,
       SUM(CASE WHEN r.Rating <= 2 THEN 1 ELSE 0 END) AS LowRatings
FROM retail_logistics.DeliveryRatings r
JOIN retail_logistics.Shipments s ON s.ShipmentID = r.ShipmentID
GROUP BY s.ShipmentCategory
ORDER BY AvgRating;
```

**Result on the full data:** 3 rows:

| Category | Ratings | AvgRating | LowRatings |
|---|---|---|---|
| Express | 5 | 3.20 | 1 |
| Freight | 31 | 3.94 | 4 |
| Standard | 33 | 3.97 | 5 |

### RETAIL_LOGISTICS-FULL-I11: Customers by shipments

*Customers*

Bucket the customers by number of shipments: `0`, `1`, `2-3`, `4+`. Per bucket: customers and their freight.

**Reference answer**

```sql
WITH c AS (
    SELECT c.CustomerID, COUNT(s.ShipmentID) AS Shipments, COALESCE(SUM(s.FreightCharge), 0) AS Freight
    FROM retail_logistics.Customers c
    LEFT JOIN retail_logistics.Shipments s ON s.CustomerID = c.CustomerID
    GROUP BY c.CustomerID
)
SELECT CASE WHEN Shipments = 0 THEN '0' WHEN Shipments = 1 THEN '1' WHEN Shipments <= 3 THEN '2-3' ELSE '4+' END AS Bucket,
       COUNT(*) AS Customers, SUM(Freight) AS Freight
FROM c
GROUP BY CASE WHEN Shipments = 0 THEN '0' WHEN Shipments = 1 THEN '1' WHEN Shipments <= 3 THEN '2-3' ELSE '4+' END
ORDER BY Bucket;
```

**Result on the full data:** 4 rows:

| Bucket | Customers | Freight |
|---|---|---|
| 0 | 12 | 0 |
| 1 | 21 | 1819.03 |
| 2-3 | 42 | 10972.86 |
| 4+ | 25 | 12425.52 |

### RETAIL_LOGISTICS-FULL-I12: Driver workload

*Drivers*

Per driver: attempts, delivered and failed attempts, with the carrier. Return the ten drivers with the most attempts.

**Reference answer**

```sql
SELECT CONCAT(d.FirstName, ' ', d.LastName) AS Driver, c.CarrierName, COUNT(*) AS Attempts,
       SUM(CASE WHEN a.AttemptOutcome = 'Delivered' THEN 1 ELSE 0 END) AS Delivered,
       SUM(CASE WHEN a.AttemptOutcome <> 'Delivered' THEN 1 ELSE 0 END) AS Failed
FROM retail_logistics.DeliveryAttempts a
JOIN retail_logistics.Drivers d ON d.DriverID = a.DriverID
JOIN retail_logistics.Carriers c ON c.CarrierID = d.CarrierID
GROUP BY d.DriverID, d.FirstName, d.LastName, c.CarrierName
ORDER BY Attempts DESC, Driver
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| Driver | CarrierName | Attempts | Delivered | Failed |
|---|---|---|---|---|
| Emma Wilson | Aspen Crest Freight Lines | 9 | 8 | 1 |
| Liam Robinson | Oak Harbor Parcel Services | 8 | 7 | 1 |
| Lucas Wilson | Laurel Creek Parcel Services | 8 | 7 | 1 |
| Noah Parker | Juniper Hill Parcel Services | 8 | 6 | 2 |
| Scarlett Lewis | Riverbend Parcel Services | 8 | 8 | 0 |

**Teaching note:** 20 of the 150 drivers made no attempt at all: check with `NOT EXISTS`.

### RETAIL_LOGISTICS-FULL-I13: Hours in each status

*Status history*

Pivot the status history to one row per shipment. Per category, for Closed shipments: shipments, average hours Pending → Open and Open → Closed (one decimal).

**Reference answer**

```sql
WITH h AS (
    SELECT ShipmentID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM retail_logistics.ShipmentStatusHistory
    GROUP BY ShipmentID
)
SELECT CASE s.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category, COUNT(*) AS Shipments,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS PendingHours,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS OpenHours
FROM h
JOIN retail_logistics.Shipments s ON s.ShipmentID = h.ShipmentID
WHERE h.ClosedAt IS NOT NULL
GROUP BY s.ShipmentCategory
ORDER BY Category;
```

**Result on the full data:** 3 rows:

| Category | Shipments | PendingHours | OpenHours |
|---|---|---|---|
| Express | 16 | 8 | 16 |
| Freight | 107 | 8 | 84 |
| Standard | 81 | 8 | 78.2 |

**Teaching note:** Pending always lasts 8 hours: the first sort scan comes 8 hours after dispatch. The difference is in the Open phase.

### RETAIL_LOGISTICS-FULL-I14: Sorting hub throughput

*Network*

Join the InTransit scans to `Hubs` by name: per sorting hub, the scans and the distinct shipments. Return the ten busiest.

**Reference answer**

```sql
SELECT h.HubName, h.Region, COUNT(*) AS Scans, COUNT(DISTINCT p.ShipmentID) AS Shipments
FROM retail_logistics.TrackingEvents t
JOIN retail_logistics.Hubs h ON h.HubName = t.LocationName
JOIN retail_logistics.ShipmentPackages p ON p.PackageID = t.PackageID
WHERE t.EventStatus = 'InTransit'
GROUP BY h.HubName, h.Region
ORDER BY Scans DESC, h.HubName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| HubName | Region | Scans | Shipments |
|---|---|---|---|
| Seattle sorting hub | West | 32 | 18 |
| Denver sorting hub | West | 25 | 18 |
| Wichita sorting hub | North | 25 | 12 |
| Austin sorting hub | South | 22 | 12 |
| Omaha sorting hub | North | 22 | 10 |

### RETAIL_LOGISTICS-FULL-I15: In transit at year end

*Open work*

For every Open shipment: reference, category, carrier, packages, and the days from its first InTransit scan to 2024-12-31. Order by days, longest first.

**Reference answer**

```sql
WITH f AS (
    SELECT p.ShipmentID, MIN(t.ScanTime) AS FirstInTransit
    FROM retail_logistics.TrackingEvents t
    JOIN retail_logistics.ShipmentPackages p ON p.PackageID = t.PackageID
    WHERE t.EventStatus = 'InTransit'
    GROUP BY p.ShipmentID
)
SELECT s.ShipmentReference, CASE s.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category, c.CarrierName, s.DeclaredPackages,
       DATEDIFF(day, f.FirstInTransit, '2024-12-31') AS DaysInTransit
FROM retail_logistics.Shipments s
JOIN f ON f.ShipmentID = s.ShipmentID
JOIN retail_logistics.Carriers c ON c.CarrierID = s.CarrierID
WHERE s.Status = 'Open'
ORDER BY DaysInTransit DESC, s.ShipmentReference;
```

**Result on the full data:** 24 rows; the first 5:

| ShipmentReference | Category | CarrierName | DeclaredPackages | DaysInTransit |
|---|---|---|---|---|
| RET-20241107-00205 | Freight | Aspen Crest Freight Lines | 3 | 54 |
| RET-20241109-00206 | Freight | Granite Peak Freight Lines | 3 | 51 |
| RET-20241110-00207 | Standard | Oak Harbor Parcel Services | 3 | 51 |
| RET-20241112-00208 | Freight | Silver Birch Freight Lines | 1 | 49 |
| RET-20241113-00209 | Express | Sage Valley Parcel Services | 3 | 48 |

## Advanced

### RETAIL_LOGISTICS-FULL-A01: Do the claims follow the rules?

*Audit*

Lost claims are only allowed on packages with no Delivered scan, Late claims only on packages delivered after the promised date. Per claim type: claims, those on an undelivered package, those on a late package, and the claims that break the rule.

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
)
SELECT c.ClaimType, COUNT(*) AS Claims,
       SUM(CASE WHEN pk.DeliveredAt IS NULL THEN 1 ELSE 0 END) AS Undelivered,
       SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) AS LatePackages,
       SUM(CASE WHEN (c.ClaimType = 'Lost' AND pk.DeliveredAt IS NOT NULL)
                  OR (c.ClaimType = 'Late' AND NOT CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate) THEN 1 ELSE 0 END) AS Broken
FROM retail_logistics.PackageClaims c
JOIN pk ON pk.PackageID = c.PackageID
GROUP BY c.ClaimType
ORDER BY Claims DESC;
```

**Result on the full data:** 3 rows:

| ClaimType | Claims | Undelivered | LatePackages | Broken |
|---|---|---|---|---|
| Damaged | 21 | 0 | 2 | 0 |
| Lost | 5 | 5 | 0 | 0 |
| Late | 4 | 0 | 4 | 0 |

### RETAIL_LOGISTICS-FULL-A02: Best carriers per service level

*Ranking*

Per carrier: delivered packages and the on-time share. Rank the carriers inside their service level with `RANK()` by on-time share (ties: more packages first), only carriers with at least 5 delivered packages, and return the top two of each level.

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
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
ORDER BY ServiceLevel, Rnk, CarrierName;
```

**Result on the full data:** 6 rows; the first 5:

| ServiceLevel | Rnk | CarrierName | Delivered | OnTimePct |
|---|---|---|---|---|
| Express | 1 | Redwood Parcel Services | 10 | 100 |
| Express | 2 | Lakeview Parcel Services | 9 | 100 |
| Freight | 1 | Copper Trail Freight Lines | 10 | 90 |
| Freight | 2 | Birch Hollow Freight Lines | 7 | 85.7 |
| Ground | 1 | Juniper Hill Parcel Services | 9 | 100 |

### RETAIL_LOGISTICS-FULL-A03: Monthly freight with growth

*Trends*

Per ship month: freight of Closed and Open shipments, the running total with `SUM() OVER` and the change from the previous month in percent with `LAG` (one decimal).

**Reference answer**

```sql
WITH m AS (
    SELECT DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1) AS Month, SUM(FreightCharge) AS Freight
    FROM retail_logistics.Shipments
    WHERE Status IN ('Closed', 'Open')
    GROUP BY DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1)
)
SELECT Month, Freight, SUM(Freight) OVER (ORDER BY Month) AS RunningTotal,
       CAST(100.0 * (Freight - LAG(Freight) OVER (ORDER BY Month)) / LAG(Freight) OVER (ORDER BY Month) AS DECIMAL(6,1)) AS ChangePct
FROM m
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Freight | RunningTotal | ChangePct |
|---|---|---|---|
| 2024-01-01 | 2677.66 | 2677.66 | NULL |
| 2024-02-01 | 2548.06 | 5225.72 | -4.8 |
| 2024-03-01 | 2584.66 | 7810.38 | 1.4 |
| 2024-04-01 | 1268.38 | 9078.76 | -50.9 |
| 2024-05-01 | 2248.07 | 11326.83 | 77.2 |

### RETAIL_LOGISTICS-FULL-A04: Days between shipments

*Customers*

Use `LAG` for the days between each customer's consecutive shipments. Per customer region: customers with a repeat shipment, average gap (one decimal), shortest and longest.

**Reference answer**

```sql
WITH g AS (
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
ORDER BY AvgGap;
```

**Result on the full data:** 4 rows:

| Region | Customers | AvgGap | Shortest | Longest |
|---|---|---|---|---|
| West | 18 | 66.5 | 1 | 189 |
| North | 16 | 75.3 | 3 | 267 |
| South | 25 | 84.3 | 3 | 330 |
| East | 8 | 95.7 | 8 | 198 |

### RETAIL_LOGISTICS-FULL-A05: Scan completeness

*Tracking*

For every package, check which of the three scans it has. Per shipment `Status`: packages, and those with a PickedUp, an InTransit and a Delivered scan. Pending packages should have only the pickup, Open ones no delivery.

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
)
SELECT s.Status, COUNT(*) AS Packages, COUNT(pk.PickedUpAt) AS PickedUp, COUNT(pk.InTransitAt) AS InTransit,
       COUNT(pk.DeliveredAt) AS Delivered
FROM pk
JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
GROUP BY s.Status
ORDER BY Packages DESC;
```

**Result on the full data:** 3 rows:

| Status | Packages | PickedUp | InTransit | Delivered |
|---|---|---|---|---|
| Closed | 363 | 363 | 363 | 363 |
| Open | 41 | 41 | 41 | 0 |
| Pending | 23 | 23 | 0 | 0 |

### RETAIL_LOGISTICS-FULL-A06: How late were the late packages?

*On time*

For delivered packages, count the days late (Delivered scan date − `PromisedDate`, 0 when on time) and pivot them by category: `On time`, `1 day`, `2 days`, `3+ days`.

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
),
d AS (
    SELECT s.ShipmentCategory,
           CASE WHEN DATEDIFF(day, pk.PromisedDate, CAST(pk.DeliveredAt AS DATE)) < 0 THEN 0
                ELSE DATEDIFF(day, pk.PromisedDate, CAST(pk.DeliveredAt AS DATE)) END AS DaysLate
    FROM pk JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
    WHERE pk.DeliveredAt IS NOT NULL
)
SELECT CASE ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category,
       SUM(CASE WHEN DaysLate = 0 THEN 1 ELSE 0 END) AS OnTime,
       SUM(CASE WHEN DaysLate = 1 THEN 1 ELSE 0 END) AS OneDay,
       SUM(CASE WHEN DaysLate = 2 THEN 1 ELSE 0 END) AS TwoDays,
       SUM(CASE WHEN DaysLate >= 3 THEN 1 ELSE 0 END) AS ThreePlus
FROM d
GROUP BY ShipmentCategory
ORDER BY Category;
```

**Result on the full data:** 3 rows:

| Category | OnTime | OneDay | TwoDays | ThreePlus |
|---|---|---|---|---|
| Express | 29 | 0 | 0 | 0 |
| Freight | 123 | 59 | 0 | 0 |
| Standard | 111 | 41 | 0 | 0 |

### RETAIL_LOGISTICS-FULL-A07: Do failed attempts hurt ratings?

*Ratings*

Mark each rated shipment by whether any of its packages had a failed doorstep attempt and whether any was late. Per combination: rated shipments and the average rating (two decimals). Aggregate per shipment first.

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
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
ORDER BY FailedAttempt, Late;
```

**Result on the full data:** 4 rows:

| FailedAttempt | Late | Ratings | AvgRating |
|---|---|---|---|
| No | No | 34 | 3.65 |
| No | Yes | 23 | 4.09 |
| Yes | No | 6 | 4.17 |
| Yes | Yes | 6 | 4.33 |

**Teaching note:** The ratings hardly move with lateness or failed attempts: a sign that customers rate something else (or that the sample is too small to tell).

### RETAIL_LOGISTICS-FULL-A08: Late share by month and category

*On time*

Pivot the late share in percent (one decimal) of delivered packages by month of the Delivered scan (rows) and category (columns).

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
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
ORDER BY Month;
```

**Result on the full data:** 11 rows; the first 5:

| Month | Delivered | Standard | Express | Freight |
|---|---|---|---|---|
| 2024-01-01 | 35 | 0 | 0 | 37.5 |
| 2024-02-01 | 36 | 50 | NULL | 20.8 |
| 2024-03-01 | 39 | 30 | 0 | 12.5 |
| 2024-04-01 | 32 | 17.6 | 0 | 36.4 |
| 2024-05-01 | 34 | 25 | NULL | 44.4 |

### RETAIL_LOGISTICS-FULL-A09: Shipments priced well above their category

*Costs*

Using the rated cost per shipment, list the shipments whose markup (freight / rated cost) is more than 0.10 above the average markup of their category. Return reference, category, carrier, freight, rated cost and markup (two decimals), highest markup first.

**Reference answer**

```sql
WITH r AS (
    SELECT p.PackageID, p.ShipmentID, r.BaseCharge + r.PerKgCharge * p.WeightKg AS RatedCost
    FROM retail_logistics.ShipmentPackages p
    JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
    JOIN retail_logistics.CarrierRates r ON r.CarrierID = s.CarrierID
         AND p.WeightKg >= r.WeightFromKg AND p.WeightKg < r.WeightToKg
),
s AS (
    SELECT sh.ShipmentID, sh.ShipmentReference, sh.ShipmentCategory, sh.CarrierID, sh.FreightCharge,
           SUM(r.RatedCost) AS Rated, sh.FreightCharge / SUM(r.RatedCost) AS Markup
    FROM retail_logistics.Shipments sh JOIN r ON r.ShipmentID = sh.ShipmentID
    GROUP BY sh.ShipmentID, sh.ShipmentReference, sh.ShipmentCategory, sh.CarrierID, sh.FreightCharge
),
a AS (SELECT *, AVG(Markup) OVER (PARTITION BY ShipmentCategory) AS CatMarkup FROM s)
SELECT a.ShipmentReference, CASE a.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category, c.CarrierName, a.FreightCharge,
       CAST(a.Rated AS DECIMAL(10,2)) AS RatedCost, CAST(a.Markup AS DECIMAL(6,2)) AS Markup,
       CAST(a.CatMarkup AS DECIMAL(6,2)) AS CategoryMarkup
FROM a
JOIN retail_logistics.Carriers c ON c.CarrierID = a.CarrierID
WHERE a.Markup > a.CatMarkup + 0.10 AND a.ShipmentCategory <> 'C'
ORDER BY a.Markup DESC, a.ShipmentReference;
```

**Result on the full data:** 4 rows:

| ShipmentReference | Category | CarrierName | FreightCharge | RatedCost | Markup | CategoryMarkup |
|---|---|---|---|---|---|---|
| RET-20241130-00220 | Express | Lakeview Parcel Services | 20.55 | 13.60 | 1.51 | 1.31 |
| RET-20240616-00111 | Express | Redwood Parcel Services | 42.67 | 29.15 | 1.46 | 1.31 |
| RET-20240320-00053 | Express | Birch Hollow Parcel Services | 43.96 | 30.76 | 1.43 | 1.31 |
| RET-20240107-00005 | Express | Redwood Parcel Services | 22.35 | 15.84 | 1.41 | 1.31 |

**Teaching note:** Freight (C) is left out: its markup is 2.7 to 4 times by design, so a fixed threshold says nothing there.

### RETAIL_LOGISTICS-FULL-A10: Claims worth more than the freight

*Claims*

Compare every claim with the `FreightCharge` of its shipment. Per claim type: claims, the amount claimed, the claims larger than the freight of the whole shipment, and the largest claim-to-freight ratio (two decimals).

**Reference answer**

```sql
SELECT c.ClaimType, COUNT(*) AS Claims, SUM(c.ClaimAmount) AS Claimed,
       SUM(CASE WHEN c.ClaimAmount > s.FreightCharge THEN 1 ELSE 0 END) AS AboveFreight,
       CAST(MAX(c.ClaimAmount / s.FreightCharge) AS DECIMAL(8,2)) AS MaxRatio
FROM retail_logistics.PackageClaims c
JOIN retail_logistics.ShipmentPackages p ON p.PackageID = c.PackageID
JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
GROUP BY c.ClaimType
ORDER BY Claimed DESC;
```

**Result on the full data:** 3 rows:

| ClaimType | Claims | Claimed | AboveFreight | MaxRatio |
|---|---|---|---|---|
| Damaged | 21 | 6338.85 | 17 | 6.51 |
| Lost | 5 | 1492.09 | 2 | 6.59 |
| Late | 4 | 103.85 | 1 | 1.07 |

**Teaching note:** Claims cover the goods, not the postage, so a claim far above the freight is normal; it is why one lost or damaged parcel can wipe out the margin of many shipments.

### RETAIL_LOGISTICS-FULL-A11: Customer freight quartiles

*Customers*

Split the customers with shipments into four groups by freight with `NTILE(4)` (1 = highest). Per quartile: customers, freight, its share in percent (one decimal) and average shipments (two decimals).

**Reference answer**

```sql
WITH c AS (SELECT CustomerID, COUNT(*) AS Shipments, SUM(FreightCharge) AS Freight FROM retail_logistics.Shipments GROUP BY CustomerID),
q AS (SELECT *, NTILE(4) OVER (ORDER BY Freight DESC, CustomerID) AS Quartile FROM c)
SELECT Quartile, COUNT(*) AS Customers, SUM(Freight) AS Freight,
       CAST(100.0 * SUM(Freight) / (SELECT SUM(Freight) FROM c) AS DECIMAL(5,1)) AS SharePct,
       CAST(AVG(1.0 * Shipments) AS DECIMAL(5,2)) AS AvgShipments
FROM q
GROUP BY Quartile
ORDER BY Quartile;
```

**Result on the full data:** 4 rows:

| Quartile | Customers | Freight | SharePct | AvgShipments |
|---|---|---|---|---|
| 1 | 22 | 13635.73 | 54.1 | 4.05 |
| 2 | 22 | 7103.54 | 28.2 | 3.18 |
| 3 | 22 | 3168.68 | 12.6 | 2.14 |
| 4 | 22 | 1309.46 | 5.2 | 1.55 |

### RETAIL_LOGISTICS-FULL-A12: Driver experience and failed attempts

*Drivers*

Measure each attempt's driver tenure in whole years at the attempt (`DATEDIFF(year, HireDate, AttemptAt)`, which counts year boundaries) and bucket it: `0-2`, `3-5`, `6-8`, `9+`. Per bucket: attempts, failed ones and the failed share in percent (one decimal).

**Reference answer**

```sql
WITH a AS (
    SELECT a.AttemptOutcome, DATEDIFF(year, d.HireDate, a.AttemptAt) AS Years
    FROM retail_logistics.DeliveryAttempts a JOIN retail_logistics.Drivers d ON d.DriverID = a.DriverID
)
SELECT CASE WHEN Years <= 2 THEN '0-2' WHEN Years <= 5 THEN '3-5' WHEN Years <= 8 THEN '6-8' ELSE '9+' END AS Tenure,
       COUNT(*) AS Attempts, SUM(CASE WHEN AttemptOutcome <> 'Delivered' THEN 1 ELSE 0 END) AS Failed,
       CAST(100.0 * SUM(CASE WHEN AttemptOutcome <> 'Delivered' THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS FailedPct
FROM a
GROUP BY CASE WHEN Years <= 2 THEN '0-2' WHEN Years <= 5 THEN '3-5' WHEN Years <= 8 THEN '6-8' ELSE '9+' END
ORDER BY Tenure;
```

**Result on the full data:** 4 rows:

| Tenure | Attempts | Failed | FailedPct |
|---|---|---|---|
| 0-2 | 45 | 5 | 11.1 |
| 3-5 | 139 | 16 | 11.5 |
| 6-8 | 95 | 8 | 8.4 |
| 9+ | 124 | 11 | 8.9 |

### RETAIL_LOGISTICS-FULL-A13: When customers rate

*Ratings*

Per rating: ratings, and the average and longest hours from the shipment's Closed status change to `RatedAt` (one decimal).

**Reference answer**

```sql
SELECT r.Rating, COUNT(*) AS Ratings,
       CAST(AVG(DATEDIFF(minute, h.ChangedAt, r.RatedAt) / 60.0) AS DECIMAL(6,1)) AS AvgHours,
       CAST(MAX(DATEDIFF(minute, h.ChangedAt, r.RatedAt) / 60.0) AS DECIMAL(6,1)) AS MaxHours
FROM retail_logistics.DeliveryRatings r
JOIN retail_logistics.ShipmentStatusHistory h ON h.ShipmentID = r.ShipmentID AND h.ToStatus = 'Closed'
GROUP BY r.Rating
ORDER BY r.Rating DESC;
```

**Result on the full data:** 5 rows:

| Rating | Ratings | AvgHours | MaxHours |
|---|---|---|---|
| 5 | 28 | 34.3 | 72 |
| 4 | 20 | 42.8 | 71 |
| 3 | 11 | 37 | 72 |
| 2 | 6 | 29.2 | 69 |
| 1 | 4 | 19.3 | 35 |

### RETAIL_LOGISTICS-FULL-A14: Days without deliveries

*Calendar*

Build every day of 2024 with a recursive CTE, count the Delivered scans per day, and return per month: days, days with no delivery and the busiest day's deliveries. (In SQL Server add `OPTION (MAXRECURSION 366)`.)

**Reference answer**

```sql
WITH days AS (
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
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Days | NoDeliveries | Busiest |
|---|---|---|---|
| 2024-01-01 | 31 | 11 | 5 |
| 2024-02-01 | 29 | 8 | 4 |
| 2024-03-01 | 31 | 7 | 5 |
| 2024-04-01 | 30 | 13 | 5 |
| 2024-05-01 | 31 | 7 | 3 |

### RETAIL_LOGISTICS-FULL-A15: Promises that fall on a weekend

*On time*

Find the weekday of `PromisedDate` without relying on `DATEFIRST`: 2024-01-01 is a Monday, so `DATEDIFF(day, '2024-01-01', PromisedDate) % 7` is 5 on Saturday and 6 on Sunday. For delivered packages: per category and weekend/weekday promise, packages and the late share in percent (one decimal).

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
)
SELECT CASE s.ShipmentCategory WHEN 'A' THEN 'Standard' WHEN 'B' THEN 'Express' ELSE 'Freight' END AS Category,
       CASE WHEN DATEDIFF(day, '2024-01-01', pk.PromisedDate) % 7 IN (5, 6) THEN 'Weekend' ELSE 'Weekday' END AS Promise,
       COUNT(*) AS Packages,
       CAST(100.0 * SUM(CASE WHEN CAST(pk.DeliveredAt AS DATE) > pk.PromisedDate THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS LatePct
FROM pk
JOIN retail_logistics.Shipments s ON s.ShipmentID = pk.ShipmentID
WHERE pk.DeliveredAt IS NOT NULL
GROUP BY s.ShipmentCategory, CASE WHEN DATEDIFF(day, '2024-01-01', pk.PromisedDate) % 7 IN (5, 6) THEN 'Weekend' ELSE 'Weekday' END
ORDER BY Category, Promise;
```

**Result on the full data:** 6 rows; the first 5:

| Category | Promise | Packages | LatePct |
|---|---|---|---|
| Express | Weekday | 21 | 0 |
| Express | Weekend | 8 | 0 |
| Freight | Weekday | 124 | 33.9 |
| Freight | Weekend | 58 | 29.3 |
| Standard | Weekday | 99 | 32.3 |

## Expert

### RETAIL_LOGISTICS-FULL-E01: A shipment fact view

*Reporting layer*

Create the view `retail_logistics.vw_ShipmentFacts` with **one row per shipment**: `ShipmentID`,
`ShipmentReference`, `ShipDate`, `Category`, `Status`, `CustomerName`, `CustomerRegion`, `Carrier`, `ServiceLevel`,
`OriginHub`, `DeliveryState`, `Packages`, `WeightKg`, `FreightCharge`, `RatedCost`, `LatePackages`,
`FailedAttempts`, `ClaimCount`, `ApprovedClaims`, `Rating` (NULL when not rated) and `TransitHours` (pickup of the
first package to delivery of the last; NULL when not delivered). Aggregate packages, scans, attempts and claims
before joining. Then query it: per `Category`, shipments, freight, rated cost, the margin (freight − rated cost −
approved claims), late packages, failed attempts and the average rating (two decimals).

Acceptance checks: the view has 240 rows and its `SUM(FreightCharge)` equals the `Shipments` total; the query returns
3 rows, and the first one is: Category = Freight, Shipments = 122, Freight = 21568.13, RatedCost = 7358.82, Margin = 9979.44, LatePackages = 59, FailedAttempts = 25, AvgRating = 3.94.

**Reference answer**

```sql
CREATE VIEW retail_logistics.vw_ShipmentFacts AS
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
),
r AS (
    SELECT p.PackageID, p.ShipmentID, r.BaseCharge + r.PerKgCharge * p.WeightKg AS RatedCost
    FROM retail_logistics.ShipmentPackages p
    JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
    JOIN retail_logistics.CarrierRates r ON r.CarrierID = s.CarrierID
         AND p.WeightKg >= r.WeightFromKg AND p.WeightKg < r.WeightToKg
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
LEFT JOIN retail_logistics.DeliveryRatings ra ON ra.ShipmentID = s.ShipmentID;
GO
SELECT Category, COUNT(*) AS Shipments, SUM(FreightCharge) AS Freight, SUM(RatedCost) AS RatedCost,
       SUM(FreightCharge - RatedCost - ApprovedClaims) AS Margin, SUM(LatePackages) AS LatePackages,
       SUM(FailedAttempts) AS FailedAttempts, CAST(AVG(1.0 * Rating) AS DECIMAL(4,2)) AS AvgRating
FROM retail_logistics.vw_ShipmentFacts
GROUP BY Category
ORDER BY Freight DESC;
```

**Result on the full data:** 3 rows:

| Category | Shipments | Freight | RatedCost | Margin | LatePackages | FailedAttempts | AvgRating |
|---|---|---|---|---|---|---|---|
| Freight | 122 | 21568.13 | 7358.82 | 9979.44 | 59 | 25 | 3.94 |
| Standard | 96 | 2597.22 | 2092.23 | 318.54 | 41 | 15 | 3.97 |
| Express | 22 | 1052.06 | 815.68 | 199.74 | 0 | 0 | 3.20 |

### RETAIL_LOGISTICS-FULL-E02: A carrier scorecard

*Carriers*

One row per carrier that delivered at least 5 packages: `CarrierName`, `ServiceLevel`, `Shipments`,
`Freight`, `Delivered` (packages), `OnTimePct` (one decimal), `FailedAttemptPct` (failed / all attempts, one
decimal), `ClaimsApproved` (amount), `AvgRating` (two decimals, NULL when not rated), `ActiveDrivers` (drivers with an
attempt) and `Drivers`. Score = `OnTimePct` − 2 × `FailedAttemptPct` − `ClaimsApproved` / 50, and return the ten
lowest scores (the carriers to review first). Aggregate each source separately.

Acceptance checks: 10 rows; the first is CarrierName = Juniper Hill Freight Lines, ServiceLevel = Freight, Shipments = 4, Freight = 495.53, Delivered = 5, OnTimePct = 40, FailedAttemptPct = 28.6, ClaimsApproved = 365.43, AvgRating = 4, ActiveDrivers = 3, Drivers = 3, Score = -24.45.

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| CarrierName | ServiceLevel | Shipments | Freight | Delivered | OnTimePct | FailedAttemptPct | ClaimsApproved | AvgRating | ActiveDrivers | Drivers | Score |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Juniper Hill Freight Lines | Freight | 4 | 495.53 | 5 | 40 | 28.6 | 365.43 | 4 | 3 | 3 | -24.45 |
| Blue Heron Freight Lines | Freight | 3 | 528.55 | 5 | 60 | 28.6 | 0 | NULL | 3 | 3 | 2.86 |
| Granite Peak Freight Lines | Freight | 9 | 1771.75 | 10 | 60 | 23.1 | 114.14 | 5 | 3 | 3 | 11.56 |
| Stonebridge Freight Lines | Freight | 4 | 523.21 | 5 | 60 | 16.7 | 552.30 | 5 | 2 | 3 | 15.62 |
| Clearwater Freight Lines | Freight | 3 | 766.59 | 7 | 42.9 | 12.5 | 0 | 4 | 3 | 3 | 17.86 |

### RETAIL_LOGISTICS-FULL-E03: Customer 360

*Customers*

Create the view `retail_logistics.vw_Customer360` with **one row per customer** (all 100):
`CustomerCode`, `CustomerName`, `Region`, `DeliveryState`, `HasBilling`, `Shipments`, `Packages`, `Freight`,
`OpenShipments` (Open or Pending), `LatePackages`, `Claims`, `ClaimedAmount`, `Ratings`, `AvgRating` (two decimals),
`FirstShipment` and `LastShipment`. Then query it: per `Region`, customers, those without shipments, freight, the
late share of their delivered packages in percent (one decimal) and the claims.

Acceptance checks: the view has 100 rows; the query returns 4 rows, and the first one is: Region = South, Customers = 36, NoShipments = 5, Freight = 8968.77, LatePct = 23.1, Claims = 13.

**Reference answer**

```sql
CREATE VIEW retail_logistics.vw_Customer360 AS
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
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
LEFT JOIN r ON r.CustomerID = cu.CustomerID;
GO
SELECT Region, COUNT(*) AS Customers, SUM(CASE WHEN Shipments = 0 THEN 1 ELSE 0 END) AS NoShipments,
       SUM(Freight) AS Freight,
       CAST(100.0 * SUM(LatePackages) / NULLIF(SUM(DeliveredPackages), 0) AS DECIMAL(5,1)) AS LatePct,
       SUM(Claims) AS Claims
FROM retail_logistics.vw_Customer360
GROUP BY Region
ORDER BY Freight DESC;
```

**Result on the full data:** 4 rows:

| Region | Customers | NoShipments | Freight | LatePct | Claims |
|---|---|---|---|---|---|
| South | 36 | 5 | 8968.77 | 23.1 | 13 |
| West | 24 | 2 | 6086.82 | 29.1 | 6 |
| North | 24 | 2 | 6081.87 | 34.8 | 7 |
| East | 16 | 3 | 4079.95 | 23.8 | 4 |

### RETAIL_LOGISTICS-FULL-E04: A hub scorecard

*Network*

One row per hub (all 50): `HubName`, `HubType`, `Region`, `Pickups` (packages picked up there),
`SortScans` (InTransit scans there), `PackagesThrough` (distinct packages scanned there), `LateThrough` (of those,
packages later delivered late), `LatePct` (one decimal, NULL when none delivered) and `Claims` (claims on packages
scanned there). Flag it `Review` when its late share is at least 35% with 10 or more delivered packages through it,
else `OK`. Return the flagged hubs, highest late share first.

Acceptance checks: 14 rows; the first is HubName = Chicago pickup station, HubType = Pickup, Region = North, Pickups = 17, SortScans = 0, PackagesThrough = 17, LateThrough = 7, LatePct = 46.7, Claims = 1, Flag = Review.

**Reference answer**

```sql
WITH pk AS (
    SELECT p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate,
           MIN(CASE WHEN t.EventStatus = 'PickedUp' THEN t.ScanTime END) AS PickedUpAt,
           MIN(CASE WHEN t.EventStatus = 'InTransit' THEN t.ScanTime END) AS InTransitAt,
           MAX(CASE WHEN t.EventStatus = 'Delivered' THEN t.ScanTime END) AS DeliveredAt
    FROM retail_logistics.ShipmentPackages p
    LEFT JOIN retail_logistics.TrackingEvents t ON t.PackageID = p.PackageID
    GROUP BY p.PackageID, p.ShipmentID, p.WeightKg, p.PromisedDate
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
ORDER BY LatePct DESC, HubName;
```

**Result on the full data:** 14 rows; the first 5:

| HubName | HubType | Region | Pickups | SortScans | PackagesThrough | LateThrough | LatePct | Claims | Flag |
|---|---|---|---|---|---|---|---|---|---|
| Chicago pickup station | Pickup | North | 17 | 0 | 17 | 7 | 46.7 | 1 | Review |
| Chicago sorting hub | Sort | North | 0 | 16 | 16 | 7 | 46.7 | 1 | Review |
| Miami pickup station | Pickup | South | 18 | 0 | 18 | 7 | 41.2 | 1 | Review |
| Miami sorting hub | Sort | South | 0 | 17 | 17 | 7 | 41.2 | 1 | Review |
| Tampa pickup station | Pickup | South | 18 | 0 | 18 | 7 | 41.2 | 2 | Review |

### RETAIL_LOGISTICS-FULL-E05: Carrier bills against the rate card

*Margin*

The carriers bill the Closed shipments at their `FreightCharge`. Finance wants, per month, how far the
bills sit above what the rate card says those shipments should cost: `Billed` (carrier invoices), `RatedCost` (rated
cost of the Closed shipments shipped that month), `ClaimsPaid` (approved claims by claim month, which the carriers
pay back), `Gap` (billed − rated cost − claims paid) and `GapPct` (gap / billed, one decimal), plus the running gap
with `SUM() OVER`. Build the month list from all three sources.

Acceptance checks: 13 rows; the first is Month = 2024-01-01, Billed = 2677.66, RatedCost = 1012.09, ClaimsPaid = 1222.06, Gap = 443.51, GapPct = 16.6, RunningGap = 443.51.

**Reference answer**

```sql
WITH r AS (
    SELECT p.PackageID, p.ShipmentID, r.BaseCharge + r.PerKgCharge * p.WeightKg AS RatedCost
    FROM retail_logistics.ShipmentPackages p
    JOIN retail_logistics.Shipments s ON s.ShipmentID = p.ShipmentID
    JOIN retail_logistics.CarrierRates r ON r.CarrierID = s.CarrierID
         AND p.WeightKg >= r.WeightFromKg AND p.WeightKg < r.WeightToKg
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
ORDER BY Month;
```

**Result on the full data:** 13 rows; the first 5:

| Month | Billed | RatedCost | ClaimsPaid | Gap | GapPct | RunningGap |
|---|---|---|---|---|---|---|
| 2024-01-01 | 2677.66 | 1012.09 | 1222.06 | 443.51 | 16.6 | 443.51 |
| 2024-02-01 | 2548.06 | 960.19 | 298.63 | 1289.24 | 50.6 | 1732.75 |
| 2024-03-01 | 2584.66 | 1038.52 | 80.65 | 1465.49 | 56.7 | 3198.24 |
| 2024-04-01 | 1268.38 | 627.39 | 696.86 | -55.87 | -4.4 | 3142.37 |
| 2024-05-01 | 2248.07 | 843.98 | 443.43 | 960.66 | 42.7 | 4103.03 |
