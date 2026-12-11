# Permian Ridge Energy: full source system — instructor solutions

[Student questions](../questions/FULL_SYSTEM.md) · [Instructor index](README.md)

Every reference answer below was run against the full data (sql/full/), and the result shown is the real one: the row count and the first rows. Any answer with the same rows is correct; column names and row order only matter where the question asks for them.

## Beginner

### OIL-FULL-B01: Sites by region and type

*Sites*

Join `Sites` to `SiteDetails`: per `Region` and `SiteType`, the number of sites and their total `StorageCapacityContainers`. Order by region and type.

**Reference answer**

```sql
SELECT s.Region, d.SiteType, COUNT(*) AS Sites, SUM(d.StorageCapacityContainers) AS Capacity
FROM oil.Sites s
JOIN oil.SiteDetails d ON d.SiteID = s.SiteID
GROUP BY s.Region, d.SiteType
ORDER BY s.Region, d.SiteType;
```

**Result on the full data:** 8 rows; the first 5:

| Region | SiteType | Sites | Capacity |
|---|---|---|---|
| East | Depot | 4 | 16841 |
| East | Terminal | 4 | 41064 |
| North | Depot | 6 | 25224 |
| North | Terminal | 6 | 62776 |
| South | Depot | 9 | 32547 |

### OIL-FULL-B02: The vehicle fleet

*Fleet*

Per `VehicleType`: vehicles, capacity in containers, and the oldest, newest and average `ModelYear` (one decimal).

**Reference answer**

```sql
SELECT VehicleType, COUNT(*) AS Vehicles, MAX(CapacityContainers) AS Capacity,
       MIN(ModelYear) AS Oldest, MAX(ModelYear) AS Newest, CAST(AVG(1.0 * ModelYear) AS DECIMAL(6,1)) AS AvgYear
FROM oil.Vehicles
GROUP BY VehicleType
ORDER BY Capacity;
```

**Result on the full data:** 3 rows:

| VehicleType | Vehicles | Capacity | Oldest | Newest | AvgYear |
|---|---|---|---|---|---|
| Box Truck | 50 | 60 | 2014 | 2024 | 2019.1 |
| Flatbed | 50 | 120 | 2014 | 2024 | 2018.5 |
| Tractor-Trailer | 50 | 400 | 2014 | 2024 | 2018.9 |

### OIL-FULL-B03: Drivers by licence

*Fleet*

Count the drivers per `LicenseClass` and `HazmatEndorsed`, with the earliest and latest `HireDate`.

**Reference answer**

```sql
SELECT LicenseClass, HazmatEndorsed, COUNT(*) AS Drivers, MIN(HireDate) AS FirstHire, MAX(HireDate) AS LastHire
FROM oil.Drivers
GROUP BY LicenseClass, HazmatEndorsed
ORDER BY LicenseClass, HazmatEndorsed;
```

**Result on the full data:** 4 rows:

| LicenseClass | HazmatEndorsed | Drivers | FirstHire | LastHire |
|---|---|---|---|---|
| CDL-A | False | 31 | 2010-01-10 | 2023-06-11 |
| CDL-A | True | 40 | 2010-08-14 | 2023-12-19 |
| CDL-B | False | 28 | 2011-04-16 | 2023-06-13 |
| CDL-B | True | 51 | 2010-02-09 | 2023-08-12 |

### OIL-FULL-B04: Product lines

*Products*

From `ProductSpecs`: per `ProductLine`, the number of products, the number of grades and the smallest and largest `PackSizeLitres`.

**Reference answer**

```sql
SELECT ProductLine, COUNT(*) AS Products, COUNT(DISTINCT Grade) AS Grades,
       MIN(PackSizeLitres) AS SmallestPack, MAX(PackSizeLitres) AS LargestPack
FROM oil.ProductSpecs
GROUP BY ProductLine
ORDER BY ProductLine;
```

**Result on the full data:** 6 rows; the first 5:

| ProductLine | Products | Grades | SmallestPack | LargestPack |
|---|---|---|---|---|
| Compressor Oil | 5 | 1 | 1 | 205 |
| Engine Oil | 10 | 2 | 1 | 205 |
| Gear Oil | 10 | 2 | 1 | 205 |
| Hydraulic Oil | 15 | 3 | 1 | 205 |
| Transmission Fluid | 5 | 1 | 1 | 205 |

### OIL-FULL-B05: Shipments by status and type

*Shipments*

Count the shipments and total `ShipmentValue` per `Status` and type, with the type shown as Contract (A), Spot (B) or Transfer (C).

**Reference answer**

```sql
SELECT Status, CASE ShipmentType WHEN 'A' THEN 'Contract' WHEN 'B' THEN 'Spot' ELSE 'Transfer' END AS Type, COUNT(*) AS Shipments, SUM(ShipmentValue) AS Value
FROM oil.Shipments
GROUP BY Status, ShipmentType
ORDER BY Status, ShipmentType;
```

**Result on the full data:** 9 rows; the first 5:

| Status | Type | Shipments | Value |
|---|---|---|---|
| Closed | Contract | 105 | 1837715.53 |
| Closed | Spot | 49 | 690130.65 |
| Closed | Transfer | 50 | 939697.58 |
| Open | Contract | 13 | 223174.65 |
| Open | Spot | 4 | 81506.62 |

### OIL-FULL-B06: Customers by industry

*Customers*

Per `Industry`: customers, total `CreditLimit` and the average `PaymentTermsDays` (one decimal). Largest credit first.

**Reference answer**

```sql
SELECT Industry, COUNT(*) AS Customers, SUM(CreditLimit) AS CreditLimit,
       CAST(AVG(1.0 * PaymentTermsDays) AS DECIMAL(5,1)) AS AvgTerms
FROM oil.Customers
GROUP BY Industry
ORDER BY CreditLimit DESC;
```

**Result on the full data:** 5 rows:

| Industry | Customers | CreditLimit | AvgTerms |
|---|---|---|---|
| Manufacturing | 26 | 4150000 | 41 |
| Construction | 14 | 3000000 | 45 |
| Mining | 13 | 2950000 | 45 |
| Transportation | 14 | 2950000 | 43.9 |
| Agriculture | 13 | 2300000 | 41.5 |

### OIL-FULL-B07: Invoices by status

*Invoices*

Count the invoices and total `InvoiceAmount` per `InvoiceStatus`.

**Reference answer**

```sql
SELECT InvoiceStatus, COUNT(*) AS Invoices, SUM(InvoiceAmount) AS Amount
FROM oil.Invoices
GROUP BY InvoiceStatus
ORDER BY Amount DESC;
```

**Result on the full data:** 3 rows:

| InvoiceStatus | Invoices | Amount |
|---|---|---|
| Paid | 132 | 2276188.01 |
| PartiallyPaid | 13 | 220443.45 |
| Unpaid | 9 | 31214.72 |

### OIL-FULL-B08: Payments by method

*Payments*

Per `PaymentMethod` in `InvoicePayments`: payments, amount and the largest single payment.

**Reference answer**

```sql
SELECT PaymentMethod, COUNT(*) AS Payments, SUM(Amount) AS Amount, MAX(Amount) AS Largest
FROM oil.InvoicePayments
GROUP BY PaymentMethod
ORDER BY Amount DESC;
```

**Result on the full data:** 3 rows:

| PaymentMethod | Payments | Amount | Largest |
|---|---|---|---|
| ACH | 54 | 1054627.98 | 90841.19 |
| Wire | 50 | 693589.24 | 51400.85 |
| Check | 66 | 628837.21 | 65237.82 |

### OIL-FULL-B09: Incidents by category and severity

*Safety*

Per `Category` and `Severity` in `SafetyIncidents`: incidents and lost work days. Order by category and severity.

**Reference answer**

```sql
SELECT Category, Severity, COUNT(*) AS Incidents, SUM(LostWorkDays) AS LostDays
FROM oil.SafetyIncidents
GROUP BY Category, Severity
ORDER BY Category, Severity;
```

**Result on the full data:** 10 rows; the first 5:

| Category | Severity | Incidents | LostDays |
|---|---|---|---|
| Equipment | Low | 5 | 0 |
| Equipment | Medium | 3 | 5 |
| Near Miss | Low | 8 | 0 |
| Slip/Trip | Low | 2 | 0 |
| Slip/Trip | Medium | 3 | 6 |

### OIL-FULL-B10: A product's list price through the year

*Prices*

Show the quarterly list prices of the product `LUBE-00003` from `ProductPriceHistory`, with the product name, oldest first, and its current `PricePerUnit` from `Products` on every row.

**Reference answer**

```sql
SELECT p.ProductName, h.EffectiveDate, h.ListPricePerUnit, p.PricePerUnit AS CurrentPrice
FROM oil.ProductPriceHistory h
JOIN oil.Products p ON p.ProductID = h.ProductID
WHERE p.ProductCode = 'LUBE-00003'
ORDER BY h.EffectiveDate;
```

**Result on the full data:** 4 rows:

| ProductName | EffectiveDate | ListPricePerUnit | CurrentPrice |
|---|---|---|---|
| Hydraulic Oil ISO 32 - 20L | 2024-01-01 | 67.36 | 68 |
| Hydraulic Oil ISO 32 - 20L | 2024-04-01 | 66.92 | 68 |
| Hydraulic Oil ISO 32 - 20L | 2024-07-01 | 66.10 | 68 |
| Hydraulic Oil ISO 32 - 20L | 2024-10-01 | 68 | 68 |

### OIL-FULL-B11: Containers on hand per site

*Inventory*

From the `SiteInventory` snapshot: the ten sites with the most containers on hand, with the number of products stocked.

**Reference answer**

```sql
SELECT s.SiteName, COUNT(*) AS Products, SUM(i.QuantityContainers) AS Containers
FROM oil.SiteInventory i
JOIN oil.Sites s ON s.SiteID = i.SiteID
GROUP BY s.SiteName
ORDER BY Containers DESC, s.SiteName
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| SiteName | Products | Containers |
|---|---|---|
| Boise Bulk Distribution Depot | 10 | 6493 |
| Detroit Lubricants Terminal | 10 | 6151 |
| Charlotte Bulk Distribution Depot | 10 | 6043 |
| Tampa Lubricants Terminal | 10 | 5793 |
| Columbus Bulk Distribution Depot | 10 | 5736 |

### OIL-FULL-B12: Monthly shipments

*Shipments*

Per month of `ShipDate`: shipments, containers (`UnitCount`) and value. Show the month as its first day.

**Reference answer**

```sql
SELECT DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1) AS Month, COUNT(*) AS Shipments,
       SUM(UnitCount) AS Containers, SUM(ShipmentValue) AS Value
FROM oil.Shipments
GROUP BY DATEFROMPARTS(YEAR(ShipDate), MONTH(ShipDate), 1)
ORDER BY Month;
```

**Result on the full data:** 12 rows; the first 5:

| Month | Shipments | Containers | Value |
|---|---|---|---|
| 2024-01-01 | 21 | 1131 | 341053.91 |
| 2024-02-01 | 19 | 1047 | 368200.45 |
| 2024-03-01 | 20 | 1156 | 238046.85 |
| 2024-04-01 | 20 | 1262 | 413412.41 |
| 2024-05-01 | 20 | 1001 | 274665.09 |

### OIL-FULL-B13: Delivery condition

*Deliveries*

Count the rows of `ShipmentDeliveries` per `DeliveryCondition` (show NULL as `Not delivered`), with how many go to a customer and how many to another site.

**Reference answer**

```sql
SELECT ISNULL(DeliveryCondition, 'Not delivered') AS Condition, COUNT(*) AS Deliveries,
       COUNT(CustomerID) AS ToCustomer, COUNT(DestinationSiteID) AS ToSite
FROM oil.ShipmentDeliveries
GROUP BY DeliveryCondition
ORDER BY Deliveries DESC;
```

**Result on the full data:** 3 rows:

| Condition | Deliveries | ToCustomer | ToSite |
|---|---|---|---|
| Good | 192 | 143 | 49 |
| Not delivered | 36 | 25 | 11 |
| Minor damage | 12 | 11 | 1 |

### OIL-FULL-B14: Status transitions

*Workflow*

Count the rows of `ShipmentStatusHistory` per `FromStatus` → `ToStatus`, with NULL shown as `(new)`.

**Reference answer**

```sql
SELECT ISNULL(FromStatus, '(new)') AS FromStatus, ToStatus, COUNT(*) AS Changes
FROM oil.ShipmentStatusHistory
GROUP BY FromStatus, ToStatus
ORDER BY Changes DESC;
```

**Result on the full data:** 3 rows:

| FromStatus | ToStatus | Changes |
|---|---|---|
| (new) | Pending | 240 |
| Pending | Open | 228 |
| Open | Closed | 204 |

### OIL-FULL-B15: Inactive carriers

*Carriers*

List the carriers whose `Active` flag is off, with their code and the number of vehicles and drivers they still have on file.

**Reference answer**

```sql
SELECT c.CarrierCode, c.CarrierName,
       (SELECT COUNT(*) FROM oil.Vehicles v WHERE v.CarrierID = c.CarrierID) AS Vehicles,
       (SELECT COUNT(*) FROM oil.Drivers d WHERE d.CarrierID = c.CarrierID) AS Drivers
FROM oil.Carriers c
WHERE c.Active = 0
ORDER BY c.CarrierCode;
```

**Result on the full data:** 3 rows:

| CarrierCode | CarrierName | Vehicles | Drivers |
|---|---|---|---|
| OC-0048 | Lakeview Industrial Freight | 3 | 3 |
| OC-0049 | Sage Valley Industrial Freight | 3 | 3 |
| OC-0050 | Birch Hollow Industrial Freight | 3 | 3 |

## Intermediate

### OIL-FULL-I01: Headers agree with their lines

*Data quality*

`ShipmentValue` must equal the sum of `Quantity * PricePerUnit` of the shipment's lines and `UnitCount` the sum of `Quantity`. Return the shipments checked and the number that break each rule.

**Reference answer**

```sql
WITH l AS (
    SELECT ShipmentID, SUM(Quantity * PricePerUnit) AS LineValue, SUM(Quantity) AS Units
    FROM oil.ShipmentItems GROUP BY ShipmentID
)
SELECT COUNT(*) AS Shipments,
       SUM(CASE WHEN s.ShipmentValue <> l.LineValue THEN 1 ELSE 0 END) AS ValueMismatches,
       SUM(CASE WHEN s.UnitCount <> l.Units THEN 1 ELSE 0 END) AS UnitMismatches
FROM oil.Shipments s
JOIN l ON l.ShipmentID = s.ShipmentID;
```

**Result on the full data:** 1 row:

| Shipments | ValueMismatches | UnitMismatches |
|---|---|---|
| 240 | 0 | 0 |

### OIL-FULL-I02: Volume shipped in litres

*Products*

Containers come in pack sizes. Per `ProductLine`: containers shipped, litres shipped (`Quantity * PackSizeLitres`) and value, on all shipments. Most litres first.

**Reference answer**

```sql
SELECT ps.ProductLine, SUM(i.Quantity) AS Containers, SUM(i.Quantity * ps.PackSizeLitres) AS Litres,
       SUM(i.Quantity * i.PricePerUnit) AS Value
FROM oil.ShipmentItems i
JOIN oil.ProductSpecs ps ON ps.ProductID = i.ProductID
GROUP BY ps.ProductLine
ORDER BY Litres DESC;
```

**Result on the full data:** 6 rows; the first 5:

| ProductLine | Containers | Litres | Value |
|---|---|---|---|
| Hydraulic Oil | 3628 | 253168 | 900872.49 |
| Gear Oil | 2396 | 145202 | 760733.65 |
| Engine Oil | 2370 | 133550 | 661178.15 |
| Transmission Fluid | 1489 | 107451 | 599811.78 |
| Turbine Oil | 1605 | 93725 | 538370.97 |

### OIL-FULL-I03: Carriers without shipments

*Carriers*

Use `NOT EXISTS` to list the carriers that carried no shipment in 2024, with their `Active` flag.

**Reference answer**

```sql
SELECT c.CarrierCode, c.CarrierName, c.Active
FROM oil.Carriers c
WHERE NOT EXISTS (SELECT 1 FROM oil.Shipments s WHERE s.CarrierID = c.CarrierID)
ORDER BY c.CarrierCode;
```

**Result on the full data:** 3 rows:

| CarrierCode | CarrierName | Active |
|---|---|---|
| OC-0048 | Lakeview Industrial Freight | False |
| OC-0049 | Sage Valley Industrial Freight | False |
| OC-0050 | Birch Hollow Industrial Freight | False |

**Teaching note:** They are exactly the three inactive carriers.

### OIL-FULL-I04: Where shipments go

*Deliveries*

Join `Shipments` to `ShipmentDeliveries`. Per shipment type: deliveries to a customer, deliveries to another site, and how many break the rule (transfers must go to a site, contract and spot to a customer).

**Reference answer**

```sql
SELECT CASE s.ShipmentType WHEN 'A' THEN 'Contract' WHEN 'B' THEN 'Spot' ELSE 'Transfer' END AS Type, COUNT(d.CustomerID) AS ToCustomer,
       COUNT(d.DestinationSiteID) AS ToSite,
       SUM(CASE WHEN (s.ShipmentType = 'C' AND d.CustomerID IS NOT NULL)
                  OR (s.ShipmentType <> 'C' AND d.DestinationSiteID IS NOT NULL) THEN 1 ELSE 0 END) AS RuleBreaks
FROM oil.Shipments s
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = s.ShipmentID
GROUP BY s.ShipmentType
ORDER BY s.ShipmentType;
```

**Result on the full data:** 3 rows:

| Type | ToCustomer | ToSite | RuleBreaks |
|---|---|---|---|
| Contract | 124 | 0 | 0 |
| Spot | 55 | 0 | 0 |
| Transfer | 0 | 61 | 0 |

### OIL-FULL-I05: Transit time

*Deliveries*

For delivered shipments: per type, the average, shortest and longest hours from `DispatchedAt` to `DeliveredAt` (average with one decimal).

**Reference answer**

```sql
SELECT CASE s.ShipmentType WHEN 'A' THEN 'Contract' WHEN 'B' THEN 'Spot' ELSE 'Transfer' END AS Type, COUNT(*) AS Delivered,
       CAST(AVG(DATEDIFF(minute, s.DispatchedAt, d.DeliveredAt) / 60.0) AS DECIMAL(6,1)) AS AvgHours,
       MIN(DATEDIFF(hour, s.DispatchedAt, d.DeliveredAt)) AS MinHours,
       MAX(DATEDIFF(hour, s.DispatchedAt, d.DeliveredAt)) AS MaxHours
FROM oil.Shipments s
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = s.ShipmentID
WHERE d.DeliveredAt IS NOT NULL
GROUP BY s.ShipmentType
ORDER BY s.ShipmentType;
```

**Result on the full data:** 3 rows:

| Type | Delivered | AvgHours | MinHours | MaxHours |
|---|---|---|---|---|
| Contract | 105 | 54.7 | 10 | 94 |
| Spot | 49 | 55.3 | 10 | 96 |
| Transfer | 50 | 49.4 | 11 | 93 |

### OIL-FULL-I06: Top customers by invoiced value

*Customers*

The ten customers with the highest invoiced amount, with `Industry`, `CreditLimit`, invoices and amount.

**Reference answer**

```sql
SELECT c.CustomerName, c.Industry, c.CreditLimit, COUNT(*) AS Invoices, SUM(i.InvoiceAmount) AS Invoiced
FROM oil.Invoices i
JOIN oil.Customers c ON c.CustomerID = i.CustomerID
GROUP BY c.CustomerName, c.Industry, c.CreditLimit
ORDER BY Invoiced DESC
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| CustomerName | Industry | CreditLimit | Invoices | Invoiced |
|---|---|---|---|---|
| Clearwater Manufacturing Boston | Manufacturing | 100000 | 4 | 165973.15 |
| Cedar Grove Farm Co-op Chicago | Agriculture | 100000 | 2 | 138120.35 |
| Redwood Mining Detroit | Mining | 50000 | 5 | 104808.53 |
| Stonebridge Machine Works Sacramento | Manufacturing | 50000 | 2 | 103440.60 |
| Harbor Point Fleet Services Omaha | Transportation | 50000 | 3 | 101865.14 |

### OIL-FULL-I07: Paid and open per invoice status

*Receivables*

Per `InvoiceStatus`: invoices, amount invoiced, amount paid (from `InvoicePayments`) and the open balance. Aggregate the payments per invoice first.

**Reference answer**

```sql
WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID)
SELECT i.InvoiceStatus, COUNT(*) AS Invoices, SUM(i.InvoiceAmount) AS Invoiced, ISNULL(SUM(p.Paid), 0) AS Paid,
       SUM(i.InvoiceAmount) - ISNULL(SUM(p.Paid), 0) AS OpenBalance
FROM oil.Invoices i
LEFT JOIN p ON p.InvoiceID = i.InvoiceID
GROUP BY i.InvoiceStatus
ORDER BY OpenBalance DESC;
```

**Result on the full data:** 3 rows:

| InvoiceStatus | Invoices | Invoiced | Paid | OpenBalance |
|---|---|---|---|---|
| PartiallyPaid | 13 | 220443.45 | 100866.42 | 119577.03 |
| Unpaid | 9 | 31214.72 | 0 | 31214.72 |
| Paid | 132 | 2276188.01 | 2276188.01 | 0 |

### OIL-FULL-I08: Vehicle fill rate

*Fleet*

Join `ShipmentAssignments` to `Vehicles` and `Shipments`. Per `VehicleType`: shipments, average containers and the average fill rate (`UnitCount / CapacityContainers`) in percent (one decimal).

**Reference answer**

```sql
SELECT v.VehicleType, COUNT(*) AS Shipments, CAST(AVG(1.0 * s.UnitCount) AS DECIMAL(6,1)) AS AvgContainers,
       CAST(AVG(100.0 * s.UnitCount / v.CapacityContainers) AS DECIMAL(5,1)) AS FillPct
FROM oil.ShipmentAssignments a
JOIN oil.Vehicles v ON v.VehicleID = a.VehicleID
JOIN oil.Shipments s ON s.ShipmentID = a.ShipmentID
GROUP BY v.VehicleType
ORDER BY v.VehicleType;
```

**Result on the full data:** 2 rows:

| VehicleType | Shipments | AvgContainers | FillPct |
|---|---|---|---|
| Box Truck | 145 | 36 | 60 |
| Flatbed | 95 | 83 | 69.1 |

**Teaching note:** No shipment needed a tractor-trailer: the largest one has 118 containers.

### OIL-FULL-I09: Busiest drivers

*Fleet*

The ten drivers with the most shipments: full name (`CONCAT`), carrier, licence class and shipments.

**Reference answer**

```sql
SELECT CONCAT(d.FirstName, ' ', d.LastName) AS Driver, c.CarrierName, d.LicenseClass, COUNT(*) AS Shipments
FROM oil.ShipmentAssignments a
JOIN oil.Drivers d ON d.DriverID = a.DriverID
JOIN oil.Carriers c ON c.CarrierID = d.CarrierID
GROUP BY d.DriverID, d.FirstName, d.LastName, c.CarrierName, d.LicenseClass
ORDER BY Shipments DESC, Driver
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| Driver | CarrierName | LicenseClass | Shipments |
|---|---|---|---|
| Ella Robinson | Pine Valley Industrial Freight | CDL-B | 7 |
| Alexander Davis | Willow Brook Bulk Transport | CDL-A | 5 |
| Ella Kim | Harbor Point Industrial Freight | CDL-A | 5 |
| Ethan Patel | Copper Trail Industrial Freight | CDL-A | 5 |
| Leo Singh | Juniper Hill Industrial Freight | CDL-B | 5 |

### OIL-FULL-I10: Incidents per site type

*Safety*

Per `SiteType`: sites, sites with at least one incident, incidents, lost work days and incidents per site (two decimals). Start from `SiteDetails` so sites without incidents count.

**Reference answer**

```sql
SELECT d.SiteType, COUNT(DISTINCT d.SiteID) AS Sites, COUNT(DISTINCT i.SiteID) AS SitesWithIncidents,
       COUNT(i.IncidentID) AS Incidents, ISNULL(SUM(i.LostWorkDays), 0) AS LostDays,
       CAST(1.0 * COUNT(i.IncidentID) / COUNT(DISTINCT d.SiteID) AS DECIMAL(5,2)) AS PerSite
FROM oil.SiteDetails d
LEFT JOIN oil.SafetyIncidents i ON i.SiteID = d.SiteID
GROUP BY d.SiteType
ORDER BY d.SiteType;
```

**Result on the full data:** 2 rows:

| SiteType | Sites | SitesWithIncidents | Incidents | LostDays | PerSite |
|---|---|---|---|---|---|
| Depot | 25 | 17 | 24 | 25 | 0.96 |
| Terminal | 25 | 14 | 16 | 14 | 0.64 |

### OIL-FULL-I11: Damage by carrier

*Deliveries*

Per carrier with at least one delivered shipment: deliveries, deliveries with `Minor damage` and the damage rate in percent (one decimal). Only carriers with damage, highest rate first.

**Reference answer**

```sql
SELECT c.CarrierName, COUNT(*) AS Delivered,
       SUM(CASE WHEN d.DeliveryCondition = 'Minor damage' THEN 1 ELSE 0 END) AS Damaged,
       CAST(100.0 * SUM(CASE WHEN d.DeliveryCondition = 'Minor damage' THEN 1 ELSE 0 END) / COUNT(*) AS DECIMAL(5,1)) AS DamagePct
FROM oil.ShipmentDeliveries d
JOIN oil.Shipments s ON s.ShipmentID = d.ShipmentID
JOIN oil.Carriers c ON c.CarrierID = s.CarrierID
WHERE d.DeliveredAt IS NOT NULL
GROUP BY c.CarrierName
HAVING SUM(CASE WHEN d.DeliveryCondition = 'Minor damage' THEN 1 ELSE 0 END) > 0
ORDER BY DamagePct DESC, c.CarrierName;
```

**Result on the full data:** 9 rows; the first 5:

| CarrierName | Delivered | Damaged | DamagePct |
|---|---|---|---|
| Granite Peak Bulk Transport | 2 | 1 | 50 |
| Prairie Creek Industrial Freight | 4 | 2 | 50 |
| Oak Harbor Industrial Freight | 7 | 2 | 28.6 |
| Summit Ridge Industrial Freight | 7 | 2 | 28.6 |
| Copper Trail Bulk Transport | 4 | 1 | 25 |

### OIL-FULL-I12: Terminal transfer flows

*Network*

Terminal transfers move stock between sites. Count them per origin region → destination region (join `Sites` twice) with the containers moved.

**Reference answer**

```sql
SELECT o.Region AS FromRegion, dst.Region AS ToRegion, COUNT(*) AS Transfers, SUM(s.UnitCount) AS Containers
FROM oil.Shipments s
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = s.ShipmentID
JOIN oil.Sites o ON o.SiteID = s.SiteID
JOIN oil.Sites dst ON dst.SiteID = d.DestinationSiteID
WHERE s.ShipmentType = 'C'
GROUP BY o.Region, dst.Region
ORDER BY Transfers DESC, FromRegion, ToRegion;
```

**Result on the full data:** 15 rows; the first 5:

| FromRegion | ToRegion | Transfers | Containers |
|---|---|---|---|
| North | South | 10 | 510 |
| South | South | 8 | 432 |
| West | South | 8 | 436 |
| South | West | 6 | 370 |
| East | North | 5 | 299 |

### OIL-FULL-I13: List price change through the year

*Prices*

Per `ProductLine`: the average list price on 2024-01-01 and on 2024-10-01 and the change in percent (one decimal). Use conditional aggregation on `ProductPriceHistory`.

**Reference answer**

```sql
SELECT ps.ProductLine,
       CAST(AVG(CASE WHEN h.EffectiveDate = '2024-01-01' THEN h.ListPricePerUnit END) AS DECIMAL(12,2)) AS JanPrice,
       CAST(AVG(CASE WHEN h.EffectiveDate = '2024-10-01' THEN h.ListPricePerUnit END) AS DECIMAL(12,2)) AS OctPrice,
       CAST(100.0 * (AVG(CASE WHEN h.EffectiveDate = '2024-10-01' THEN h.ListPricePerUnit END)
                     - AVG(CASE WHEN h.EffectiveDate = '2024-01-01' THEN h.ListPricePerUnit END))
            / AVG(CASE WHEN h.EffectiveDate = '2024-01-01' THEN h.ListPricePerUnit END) AS DECIMAL(5,1)) AS ChangePct
FROM oil.ProductPriceHistory h
JOIN oil.ProductSpecs ps ON ps.ProductID = h.ProductID
GROUP BY ps.ProductLine
ORDER BY ps.ProductLine;
```

**Result on the full data:** 6 rows; the first 5:

| ProductLine | JanPrice | OctPrice | ChangePct |
|---|---|---|---|
| Compressor Oil | 350.55 | 360.84 | 2.9 |
| Engine Oil | 279.48 | 291 | 4.1 |
| Gear Oil | 313.35 | 311.37 | -0.6 |
| Hydraulic Oil | 206.27 | 209.52 | 1.6 |
| Transmission Fluid | 324.16 | 325.92 | 0.5 |

### OIL-FULL-I14: Sites over capacity

*Inventory*

Compare the containers on hand (`SiteInventory`) with `StorageCapacityContainers`. List the sites holding more than their capacity, with the fill in percent (one decimal), fullest first.

**Reference answer**

```sql
WITH inv AS (SELECT SiteID, SUM(QuantityContainers) AS OnHand FROM oil.SiteInventory GROUP BY SiteID)
SELECT s.SiteName, d.SiteType, inv.OnHand, d.StorageCapacityContainers AS Capacity,
       CAST(100.0 * inv.OnHand / d.StorageCapacityContainers AS DECIMAL(6,1)) AS FillPct
FROM inv
JOIN oil.Sites s ON s.SiteID = inv.SiteID
JOIN oil.SiteDetails d ON d.SiteID = inv.SiteID
WHERE inv.OnHand > d.StorageCapacityContainers
ORDER BY FillPct DESC;
```

**Result on the full data:** 17 rows; the first 5:

| SiteName | SiteType | OnHand | Capacity | FillPct |
|---|---|---|---|---|
| Detroit Bulk Distribution Depot | Depot | 5178 | 2171 | 238.5 |
| Tulsa Bulk Distribution Depot | Depot | 3933 | 1668 | 235.8 |
| Dallas Bulk Distribution Depot | Depot | 3569 | 1587 | 224.9 |
| Richmond Bulk Distribution Depot | Depot | 4089 | 2005 | 203.9 |
| Boise Bulk Distribution Depot | Depot | 6493 | 3423 | 189.7 |

### OIL-FULL-I15: Shipments still in progress

*Workflow*

List the Open shipments with their site, carrier, type, value and the days since dispatch as of 2025-01-01, oldest first.

**Reference answer**

```sql
SELECT s.ShipmentReference, st.SiteName, c.CarrierName, CASE s.ShipmentType WHEN 'A' THEN 'Contract' WHEN 'B' THEN 'Spot' ELSE 'Transfer' END AS Type,
       s.ShipmentValue, DATEDIFF(day, s.DispatchedAt, '2025-01-01') AS DaysOpen
FROM oil.Shipments s
JOIN oil.Sites st ON st.SiteID = s.SiteID
JOIN oil.Carriers c ON c.CarrierID = s.CarrierID
WHERE s.Status = 'Open'
ORDER BY DaysOpen DESC, s.ShipmentReference;
```

**Result on the full data:** 24 rows; the first 5:

| ShipmentReference | SiteName | CarrierName | Type | ShipmentValue | DaysOpen |
|---|---|---|---|---|---|
| OIL-20241107-00205 | Baltimore Lubricants Terminal | Birch Hollow Bulk Transport | Transfer | 524.79 | 55 |
| OIL-20241109-00206 | Nashville Bulk Distribution Depot | Birch Hollow Bulk Transport | Contract | 8498.76 | 53 |
| OIL-20241110-00207 | Charlotte Bulk Distribution Depot | Granite Peak Industrial Freight | Contract | 713 | 52 |
| OIL-20241112-00208 | Phoenix Bulk Distribution Depot | Cedar Grove Industrial Freight | Contract | 7050 | 50 |
| OIL-20241113-00209 | Madison Lubricants Terminal | Pine Valley Industrial Freight | Transfer | 7227.72 | 49 |

## Advanced

### OIL-FULL-A01: Price realization against list (as-of join)

*Prices*

Each line should be priced near the list price **in effect on the ship date**. Turn `ProductPriceHistory` into ranges with `LEAD(EffectiveDate)` and join every line to the price whose range contains `ShipDate`. Per `ProductLine`: lines, lines at, below and above list, and the average deviation from list in percent (two decimals).

**Reference answer**

```sql
WITH ph AS (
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
ORDER BY ps.ProductLine;
```

**Result on the full data:** 6 rows; the first 5:

| ProductLine | Lines | AtList | BelowList | AboveList | AvgDeviationPct |
|---|---|---|---|---|---|
| Compressor Oil | 65 | 5 | 9 | 51 | 3.39 |
| Engine Oil | 89 | 10 | 30 | 49 | 0.72 |
| Gear Oil | 89 | 5 | 33 | 51 | 1.01 |
| Hydraulic Oil | 138 | 9 | 50 | 79 | 0.76 |
| Transmission Fluid | 52 | 9 | 12 | 31 | 2.13 |

**Teaching note:** Comparing with Products.PricePerUnit (the current price) instead would judge January lines against October prices.

### OIL-FULL-A02: Vehicle and driver rule audit

*Fleet*

Audit `ShipmentAssignments`: (1) the vehicle and (2) the driver belong to the shipment's carrier, (3) the vehicle holds the containers and (4) it is the smallest vehicle of that carrier that does. Return the assignments checked and the breaks of each rule.

**Reference answer**

```sql
SELECT COUNT(*) AS Assignments,
       SUM(CASE WHEN v.CarrierID <> s.CarrierID THEN 1 ELSE 0 END) AS VehicleOtherCarrier,
       SUM(CASE WHEN d.CarrierID <> s.CarrierID THEN 1 ELSE 0 END) AS DriverOtherCarrier,
       SUM(CASE WHEN v.CapacityContainers < s.UnitCount THEN 1 ELSE 0 END) AS TooSmall,
       SUM(CASE WHEN v.CapacityContainers > (SELECT MIN(v2.CapacityContainers) FROM oil.Vehicles v2
                                             WHERE v2.CarrierID = s.CarrierID AND v2.CapacityContainers >= s.UnitCount)
                THEN 1 ELSE 0 END) AS NotSmallest
FROM oil.ShipmentAssignments a
JOIN oil.Shipments s ON s.ShipmentID = a.ShipmentID
JOIN oil.Vehicles v ON v.VehicleID = a.VehicleID
JOIN oil.Drivers d ON d.DriverID = a.DriverID;
```

**Result on the full data:** 1 row:

| Assignments | VehicleOtherCarrier | DriverOtherCarrier | TooSmall | NotSmallest |
|---|---|---|---|---|
| 240 | 0 | 0 | 0 | 0 |

### OIL-FULL-A03: Invoice rule audit

*Receivables*

Audit the invoices: `InvoiceAmount` = `ShipmentValue`; `DueDate` = `InvoiceDate` + the customer's `PaymentTermsDays`; `InvoiceDate` = the delivery date; the invoice customer is the delivery customer. Also count the delivered customer shipments that have **no** invoice.

**Reference answer**

```sql
SELECT COUNT(*) AS Invoices,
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
JOIN oil.ShipmentDeliveries d ON d.ShipmentID = i.ShipmentID;
```

**Result on the full data:** 1 row:

| Invoices | WrongAmount | WrongDueDate | NotOnDelivery | WrongCustomer | NotInvoiced |
|---|---|---|---|---|---|
| 154 | 0 | 0 | 0 | 0 | 0 |

### OIL-FULL-A04: Invoice status follows the payments

*Receivables*

`InvoiceStatus` must follow the cash: Paid when payments sum to the amount, PartiallyPaid when some but less, Unpaid when none. Derive the status from `InvoicePayments` and count the invoices per stored status and derived status.

**Reference answer**

```sql
WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID)
SELECT i.InvoiceStatus AS Stored,
       CASE WHEN p.Paid IS NULL THEN 'Unpaid' WHEN p.Paid >= i.InvoiceAmount THEN 'Paid' ELSE 'PartiallyPaid' END AS Derived,
       COUNT(*) AS Invoices
FROM oil.Invoices i
LEFT JOIN p ON p.InvoiceID = i.InvoiceID
GROUP BY i.InvoiceStatus,
         CASE WHEN p.Paid IS NULL THEN 'Unpaid' WHEN p.Paid >= i.InvoiceAmount THEN 'Paid' ELSE 'PartiallyPaid' END
ORDER BY Stored;
```

**Result on the full data:** 3 rows:

| Stored | Derived | Invoices |
|---|---|---|
| Paid | Paid | 132 |
| PartiallyPaid | PartiallyPaid | 13 |
| Unpaid | Unpaid | 9 |

### OIL-FULL-A05: Who pays late

*Receivables*

For Paid invoices, the payment date is the date of the **last** payment. Per customer `Industry`: paid invoices, how many were paid after the due date, the late share (one decimal) and the average days late of the late ones (one decimal).

**Reference answer**

```sql
WITH p AS (SELECT InvoiceID, MAX(PaymentDate) AS PaidOn FROM oil.InvoicePayments GROUP BY InvoiceID),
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
ORDER BY LatePct DESC;
```

**Result on the full data:** 5 rows:

| Industry | PaidInvoices | PaidLate | LatePct | AvgDaysLate |
|---|---|---|---|---|
| Construction | 16 | 9 | 56.3 | 13.3 |
| Manufacturing | 39 | 19 | 48.7 | 10.3 |
| Transportation | 29 | 13 | 44.8 | 13 |
| Mining | 28 | 11 | 39.3 | 12.7 |
| Agriculture | 20 | 5 | 25 | 14.2 |

### OIL-FULL-A06: Receivables aging

*Receivables*

As of 2024-12-31, put every invoice with an open balance into an aging bucket by days past due: `Not due`, `1-30`, `31-60`, `61-90`, `90+`. Per bucket: invoices and open balance, in bucket order.

**Reference answer**

```sql
WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID),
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
ORDER BY k;
```

**Result on the full data:** 4 rows:

| Bucket | Invoices | OpenBalance |
|---|---|---|
| 1-30 | 1 | 1635.23 |
| 31-60 | 3 | 14776.41 |
| 61-90 | 3 | 2268.77 |
| 90+ | 15 | 132111.34 |

### OIL-FULL-A07: Credit exposure

*Receivables*

Per customer: open balance as of today (invoiced − paid), `CreditLimit` and utilization in percent (one decimal). Return the customers with an open balance, highest utilization first.

**Reference answer**

```sql
WITH p AS (SELECT InvoiceID, SUM(Amount) AS Paid FROM oil.InvoicePayments GROUP BY InvoiceID),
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
ORDER BY UtilizationPct DESC, c.CustomerName;
```

**Result on the full data:** 17 rows; the first 5:

| CustomerName | Industry | OpenBalance | CreditLimit | UtilizationPct |
|---|---|---|---|---|
| Cedar Grove Farm Co-op Chicago | Agriculture | 46090.59 | 100000 | 46.1 |
| Oak Harbor Manufacturing Boise | Manufacturing | 10109.97 | 50000 | 20.2 |
| Summit Ridge Mining Tulsa | Mining | 9399.21 | 50000 | 18.8 |
| Clearwater Fleet Services Boston | Transportation | 7591.08 | 50000 | 15.2 |
| Laurel Creek Fleet Services Nashville | Transportation | 11651.96 | 100000 | 11.7 |

### OIL-FULL-A08: Running value by site type

*Trends*

Per `SiteType` and month: value shipped and the running total within the site type (`SUM() OVER (PARTITION BY ... ORDER BY ...)`).

**Reference answer**

```sql
WITH m AS (
    SELECT d.SiteType, DATEFROMPARTS(YEAR(s.ShipDate), MONTH(s.ShipDate), 1) AS Month, SUM(s.ShipmentValue) AS Value
    FROM oil.Shipments s
    JOIN oil.SiteDetails d ON d.SiteID = s.SiteID
    GROUP BY d.SiteType, DATEFROMPARTS(YEAR(s.ShipDate), MONTH(s.ShipDate), 1)
)
SELECT SiteType, Month, Value,
       SUM(Value) OVER (PARTITION BY SiteType ORDER BY Month ROWS UNBOUNDED PRECEDING) AS RunningValue
FROM m
ORDER BY SiteType, Month;
```

**Result on the full data:** 24 rows; the first 5:

| SiteType | Month | Value | RunningValue |
|---|---|---|---|
| Depot | 2024-01-01 | 198613.22 | 198613.22 |
| Depot | 2024-02-01 | 317284.59 | 515897.81 |
| Depot | 2024-03-01 | 44847 | 560744.81 |
| Depot | 2024-04-01 | 164582.88 | 725327.69 |
| Depot | 2024-05-01 | 116998.38 | 842326.07 |

### OIL-FULL-A09: Top two sites per region

*Sites*

Rank the origin sites inside their `Region` by value shipped with `DENSE_RANK` and return the top two of each region with their share of the region (one decimal).

**Reference answer**

```sql
WITH v AS (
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
ORDER BY Region, Rnk;
```

**Result on the full data:** 8 rows; the first 5:

| Region | Rnk | SiteName | Value | SharePct |
|---|---|---|---|---|
| East | 1 | Pittsburgh Lubricants Terminal | 220349.27 | 39.2 |
| East | 2 | Baltimore Bulk Distribution Depot | 112130.23 | 19.9 |
| North | 1 | Madison Lubricants Terminal | 129293.75 | 13.6 |
| North | 2 | Detroit Bulk Distribution Depot | 111479.35 | 11.7 |
| South | 1 | Raleigh Lubricants Terminal | 168291.56 | 10.5 |

### OIL-FULL-A10: Time in each status

*Workflow*

Pivot `ShipmentStatusHistory` to one row per shipment. For delivered shipments, per type: the average hours Pending → Open and Open → Closed (one decimal).

**Reference answer**

```sql
WITH h AS (
    SELECT ShipmentID,
           MAX(CASE WHEN ToStatus = 'Pending' THEN ChangedAt END) AS PendingAt,
           MAX(CASE WHEN ToStatus = 'Open' THEN ChangedAt END) AS OpenAt,
           MAX(CASE WHEN ToStatus = 'Closed' THEN ChangedAt END) AS ClosedAt
    FROM oil.ShipmentStatusHistory
    GROUP BY ShipmentID
)
SELECT CASE s.ShipmentType WHEN 'A' THEN 'Contract' WHEN 'B' THEN 'Spot' ELSE 'Transfer' END AS Type, COUNT(*) AS Shipments,
       CAST(AVG(DATEDIFF(minute, h.PendingAt, h.OpenAt) / 60.0) AS DECIMAL(6,1)) AS HoursPending,
       CAST(AVG(DATEDIFF(minute, h.OpenAt, h.ClosedAt) / 60.0) AS DECIMAL(6,1)) AS HoursOpen
FROM h
JOIN oil.Shipments s ON s.ShipmentID = h.ShipmentID
WHERE h.ClosedAt IS NOT NULL
GROUP BY s.ShipmentType
ORDER BY s.ShipmentType;
```

**Result on the full data:** 3 rows:

| Type | Shipments | HoursPending | HoursOpen |
|---|---|---|---|
| Contract | 105 | 28 | 26.8 |
| Spot | 49 | 28.8 | 26.5 |
| Transfer | 50 | 23.5 | 26 |

### OIL-FULL-A11: Incident rate per region

*Safety*

Safety teams compare incidents with activity. Per `Region`: shipments dispatched, incidents, lost work days and incidents per 100 shipments (two decimals). Aggregate shipments and incidents separately.

**Reference answer**

```sql
WITH sh AS (SELECT st.Region, COUNT(*) AS Shipments
            FROM oil.Shipments s JOIN oil.Sites st ON st.SiteID = s.SiteID GROUP BY st.Region),
inc AS (SELECT st.Region, COUNT(*) AS Incidents, SUM(i.LostWorkDays) AS LostDays
        FROM oil.SafetyIncidents i JOIN oil.Sites st ON st.SiteID = i.SiteID GROUP BY st.Region)
SELECT sh.Region, sh.Shipments, ISNULL(inc.Incidents, 0) AS Incidents, ISNULL(inc.LostDays, 0) AS LostDays,
       CAST(100.0 * ISNULL(inc.Incidents, 0) / sh.Shipments AS DECIMAL(6,2)) AS Per100Shipments
FROM sh
LEFT JOIN inc ON inc.Region = sh.Region
ORDER BY Per100Shipments DESC;
```

**Result on the full data:** 4 rows:

| Region | Shipments | Incidents | LostDays | Per100Shipments |
|---|---|---|---|---|
| East | 31 | 7 | 3 | 22.58 |
| North | 63 | 12 | 9 | 19.05 |
| South | 91 | 14 | 22 | 15.38 |
| West | 55 | 7 | 5 | 12.73 |

**Teaching note:** Joining incidents to shipments row by row would multiply each incident by the site's shipments.

### OIL-FULL-A12: Days between deliveries

*Customers*

With `LAG`, find the days between consecutive deliveries to the same customer. Per `Industry`: customers with two or more deliveries, the average gap and the longest gap in days.

**Reference answer**

```sql
WITH d AS (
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
ORDER BY AvgGapDays;
```

**Result on the full data:** 5 rows:

| Industry | Customers | AvgGapDays | LongestGap |
|---|---|---|---|
| Transportation | 11 | 75.7 | 189 |
| Agriculture | 7 | 79.5 | 153 |
| Mining | 11 | 83.4 | 215 |
| Construction | 5 | 88.6 | 203 |
| Manufacturing | 12 | 99.9 | 299 |

### OIL-FULL-A13: Product mix by region (pivot)

*Products*

Pivot the value shipped by origin `Region` (rows) and `ProductLine` (one column per line: Compressor, Engine, Gear, Hydraulic, Transmission, Turbine) with conditional aggregation, plus a total column.

**Reference answer**

```sql
SELECT st.Region,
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
ORDER BY Total DESC;
```

**Result on the full data:** 4 rows:

| Region | Compressor | Engine | Gear | Hydraulic | Transmission | Turbine | Total |
|---|---|---|---|---|---|---|---|
| South | 299892.96 | 160312.87 | 283388.87 | 365827.78 | 195987.44 | 296637.35 | 1602047.27 |
| North | 142833.34 | 137717.82 | 102657.56 | 277235.64 | 160960.38 | 132639.25 | 954043.99 |
| West | 68104.73 | 198723.62 | 240928.65 | 167898.01 | 164480.20 | 34842.05 | 874977.26 |
| East | 21980.24 | 164423.84 | 133758.57 | 89911.06 | 78383.76 | 74252.32 | 562709.79 |

### OIL-FULL-A14: Months of stock cover

*Inventory*

For each product: containers on hand across all sites, the average containers shipped per month in 2024 (total / 12, one decimal) and the months of cover (on hand / monthly average, one decimal). The ten products with the least cover; products never shipped have no cover figure and go last.

**Reference answer**

```sql
WITH onhand AS (SELECT ProductID, SUM(QuantityContainers) AS OnHand FROM oil.SiteInventory GROUP BY ProductID),
shipped AS (SELECT ProductID, SUM(Quantity) / 12.0 AS PerMonth FROM oil.ShipmentItems GROUP BY ProductID)
SELECT p.ProductCode, p.ProductName, o.OnHand, CAST(s.PerMonth AS DECIMAL(8,1)) AS PerMonth,
       CAST(o.OnHand / s.PerMonth AS DECIMAL(10,1)) AS MonthsCover
FROM oil.Products p
JOIN onhand o ON o.ProductID = p.ProductID
LEFT JOIN shipped s ON s.ProductID = p.ProductID
ORDER BY CASE WHEN s.PerMonth IS NULL THEN 1 ELSE 0 END, MonthsCover, p.ProductCode
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| ProductCode | ProductName | OnHand | PerMonth | MonthsCover |
|---|---|---|---|---|
| LUBE-00027 | Compressor Oil ISO 46 - 5L | 1439 | 35 | 41.1 |
| LUBE-00037 | Engine Oil SAE 15W-40 - 5L | 3178 | 31.7 | 100.4 |
| LUBE-00010 | Hydraulic Oil ISO 46 - 205L | 2473 | 24.6 | 100.6 |
| LUBE-00032 | Turbine Oil ISO 32 - 5L | 3726 | 34.3 | 108.8 |
| LUBE-00014 | Hydraulic Oil ISO 68 - 60L | 2586 | 23.4 | 110.4 |

### OIL-FULL-A15: Drivers across vehicle types

*Fleet*

Which drivers drove more than one vehicle type? Per driver with two or more types: name, carrier, the types (`STRING_AGG` in alphabetical order, each once) and shipments.

**Reference answer**

```sql
WITH dt AS (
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
ORDER BY Shipments DESC, Driver;
```

**Result on the full data:** 43 rows; the first 5:

| Driver | CarrierName | VehicleTypes | Shipments |
|---|---|---|---|
| Ella Robinson | Pine Valley Industrial Freight | Box Truck, Flatbed | 7 |
| Ethan Patel | Copper Trail Industrial Freight | Box Truck, Flatbed | 5 |
| Leo Singh | Juniper Hill Industrial Freight | Box Truck, Flatbed | 5 |
| Amelia Rivera | Elm Grove Bulk Transport | Box Truck, Flatbed | 4 |
| Avery Singh | Cedar Grove Industrial Freight | Box Truck, Flatbed | 4 |

**Teaching note:** Grouping first by driver and type makes each type appear once in STRING_AGG; SQL Server has no STRING_AGG(DISTINCT ...).

## Expert

### OIL-FULL-E01: A shipment fact view

*Reporting layer*

Create the view `oil.vw_ShipmentFacts` with **one row per shipment**: `ShipmentID`, `ShipDate`, `Type`
(Contract, Spot, Transfer), `Status`, `OriginSite`, `Region`, `SiteType`, `Carrier`, `VehicleType`, `Driver`, `Lines`,
`Containers`, `Litres`, `ShipmentValue`, `ListValue` (lines at the list price in effect on the ship date), `Customer`
(NULL for transfers), `DestinationSite` (NULL for customer shipments), `TransitHours` (NULL when not delivered),
`Condition`, `Invoiced` and `Paid` (0 when none). Aggregate lines and payments before joining. Then query it: per
`Type`, shipments, value, list value, price realization (value / list value in percent, two decimals), invoiced and
paid.

Acceptance checks: the view has 240 rows and its `SUM(ShipmentValue)` equals the `Shipments` total; the query returns
3 rows, and the first one is: Type = Contract, Shipments = 124, Value = 2136427.54, ListValue = 2103515.19, RealizationPct = 101.56, Invoiced = 1837715.53, Paid = 1713952.90, ViewRows = 240, ValueCheck = 0.

**Reference answer**

```sql
CREATE VIEW oil.vw_ShipmentFacts AS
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
LEFT JOIN inv ON inv.ShipmentID = s.ShipmentID;
GO
SELECT Type, COUNT(*) AS Shipments, SUM(ShipmentValue) AS Value, SUM(ListValue) AS ListValue,
       CAST(100.0 * SUM(ShipmentValue) / SUM(ListValue) AS DECIMAL(6,2)) AS RealizationPct,
       SUM(Invoiced) AS Invoiced, SUM(Paid) AS Paid,
       (SELECT COUNT(*) FROM oil.vw_ShipmentFacts) AS ViewRows,
       (SELECT SUM(ShipmentValue) FROM oil.vw_ShipmentFacts) - (SELECT SUM(ShipmentValue) FROM oil.Shipments) AS ValueCheck
FROM oil.vw_ShipmentFacts
GROUP BY Type
ORDER BY Value DESC;
```

**Result on the full data:** 3 rows:

| Type | Shipments | Value | ListValue | RealizationPct | Invoiced | Paid | ViewRows | ValueCheck |
|---|---|---|---|---|---|---|---|---|
| Contract | 124 | 2136427.54 | 2103515.19 | 101.56 | 1837715.53 | 1713952.90 | 240 | 0 |
| Transfer | 61 | 1082417.28 | 1071401.43 | 101.03 | 0 | 0 | 240 | 0 |
| Spot | 55 | 774933.49 | 768034.35 | 100.90 | 690130.65 | 663101.53 | 240 | 0 |

### OIL-FULL-E02: Customer statement as of year end

*Receivables*

Create the view `oil.vw_CustomerAR` with **one row per customer** (all 80, including those never
invoiced): `CustomerName`, `Industry`, `CreditLimit`, `PaymentTermsDays`, `Invoices`, `Invoiced`, `Paid`, `OpenBalance`,
`Over90Balance` (open balance of invoices more than 90 days past due on 2024-12-31), `OldestDueDate` of an open
invoice, `PaidLateCount` (invoices whose last payment came after the due date) and `CreditAvailable` (limit − open
balance). Then query it: per `Industry`, customers, invoiced, open, the balance over 90 days and its share of open in
percent (one decimal, NULL when nothing is open), and the invoices paid late.

Acceptance checks: the view has 80 rows and `SUM(OpenBalance)` is 150,791.75; the query returns 5 rows, and the
first one is: Industry = Agriculture, Customers = 13, Invoiced = 335089.71, OpenBalance = 46090.59, Over90 = 46090.59, Over90Pct = 100, PaidLate = 6, ViewRows = 80.

**Reference answer**

```sql
CREATE VIEW oil.vw_CustomerAR AS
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
LEFT JOIN iv ON iv.CustomerID = c.CustomerID;
GO
SELECT Industry, COUNT(*) AS Customers, SUM(Invoiced) AS Invoiced, SUM(OpenBalance) AS OpenBalance,
       SUM(Over90Balance) AS Over90,
       CAST(100.0 * SUM(Over90Balance) / NULLIF(SUM(OpenBalance), 0) AS DECIMAL(5,1)) AS Over90Pct,
       SUM(PaidLateCount) AS PaidLate,
       (SELECT COUNT(*) FROM oil.vw_CustomerAR) AS ViewRows
FROM oil.vw_CustomerAR
GROUP BY Industry
ORDER BY OpenBalance DESC;
```

**Result on the full data:** 5 rows:

| Industry | Customers | Invoiced | OpenBalance | Over90 | Over90Pct | PaidLate | ViewRows |
|---|---|---|---|---|---|---|---|
| Agriculture | 13 | 335089.71 | 46090.59 | 46090.59 | 100 | 6 | 80 |
| Mining | 13 | 473909.01 | 36920.93 | 33128.90 | 89.7 | 13 | 80 |
| Transportation | 14 | 540570.50 | 33916.49 | 33916.49 | 100 | 14 | 80 |
| Manufacturing | 26 | 963221.91 | 31629.32 | 18936.60 | 59.9 | 21 | 80 |
| Construction | 14 | 215055.05 | 2234.42 | 38.76 | 1.7 | 10 | 80 |

### OIL-FULL-E03: A carrier scorecard

*Carriers*

One row per carrier that carried shipments: `Shipments`, `Value`, `AvgTransitHours` (delivered, one
decimal), `DamagePct` (Minor damage / delivered, one decimal), `FillPct` (average `UnitCount / CapacityContainers` of
the assigned vehicles, one decimal), `DriversUsed`, `VehiclesUsed` and `FleetSize`. Rank them by a score =
`FillPct` − 2 × `AvgTransitHours` / 10 − 5 × `DamagePct` and return the ten best.

Acceptance checks: 10 rows; the first is CarrierName = Juniper Hill Bulk Transport, Shipments = 5, Value = 99226.78, AvgTransitHours = 57, DamagePct = 0, FillPct = 82.3, DriversUsed = 3, VehiclesUsed = 2, FleetSize = 3, Score = 70.93.

**Reference answer**

```sql
WITH s AS (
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
OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY;
```

**Result on the full data:** 10 rows; the first 5:

| CarrierName | Shipments | Value | AvgTransitHours | DamagePct | FillPct | DriversUsed | VehiclesUsed | FleetSize | Score |
|---|---|---|---|---|---|---|---|---|---|
| Juniper Hill Bulk Transport | 5 | 99226.78 | 57 | 0 | 82.3 | 3 | 2 | 3 | 70.93 |
| Prairie Creek Bulk Transport | 4 | 94364.82 | 82.3 | 0 | 83.8 | 2 | 2 | 3 | 67.28 |
| Elm Grove Industrial Freight | 2 | 21884.71 | 17 | 0 | 67.9 | 2 | 2 | 3 | 64.52 |
| Redwood Industrial Freight | 6 | 78059.10 | 46.6 | 0 | 73.5 | 3 | 2 | 3 | 64.15 |
| Aspen Crest Industrial Freight | 5 | 186917.72 | 42.2 | 0 | 72.3 | 2 | 2 | 3 | 63.89 |

**Teaching note:** A carrier whose shipments are all still in transit has no transit time or damage rate yet; ISNULL keeps it rankable.

### OIL-FULL-E04: A site 360

*Sites*

One row per site (all 50): `SiteName`, `Region`, `SiteType`, `ShipmentsOut`, `ValueOut`, `TransfersIn`
(transfers delivered to it), `OnHand` (inventory snapshot), `Capacity`, `FillPct` (one decimal), `Incidents`,
`LostDays`, and a `Flag`: `Over capacity` when on hand exceeds capacity, else `Safety review` when it has 2 or more
incidents, else `OK`. Aggregate each source separately. Return the flagged sites, over-capacity first, then by fill.

Acceptance checks: 20 rows; the first is SiteName = Detroit Bulk Distribution Depot, Region = North, SiteType = Depot, ShipmentsOut = 5, ValueOut = 111479.35, TransfersIn = 0, OnHand = 5178, Capacity = 2171, FillPct = 238.5, Incidents = 1, LostDays = 0, Flag = Over capacity.

**Reference answer**

```sql
WITH outb AS (SELECT SiteID, COUNT(*) AS ShipmentsOut, SUM(ShipmentValue) AS ValueOut FROM oil.Shipments GROUP BY SiteID),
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
ORDER BY CASE Flag WHEN 'Over capacity' THEN 1 ELSE 2 END, Fill DESC;
```

**Result on the full data:** 20 rows; the first 5:

| SiteName | Region | SiteType | ShipmentsOut | ValueOut | TransfersIn | OnHand | Capacity | FillPct | Incidents | LostDays | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Detroit Bulk Distribution Depot | North | Depot | 5 | 111479.35 | 0 | 5178 | 2171 | 238.5 | 1 | 0 | Over capacity |
| Tulsa Bulk Distribution Depot | South | Depot | 4 | 93877.55 | 0 | 3933 | 1668 | 235.8 | 0 | 0 | Over capacity |
| Dallas Bulk Distribution Depot | South | Depot | 4 | 122874.18 | 1 | 3569 | 1587 | 224.9 | 1 | 0 | Over capacity |
| Richmond Bulk Distribution Depot | East | Depot | 6 | 79118.20 | 0 | 4089 | 2005 | 203.9 | 2 | 0 | Over capacity |
| Boise Bulk Distribution Depot | West | Depot | 4 | 33742.34 | 0 | 6493 | 3423 | 189.7 | 0 | 0 | Over capacity |

### OIL-FULL-E05: Monthly price realization

*Prices*

Pricing wants a monthly view of what was charged against list. Per ship month and `ProductLine`: value
charged, value at the list price in effect on the ship date (as-of join on `ProductPriceHistory`), the variance
(charged − list) and realization in percent (two decimals). Then keep only the product line and month with the worst
realization of each product line (`ROW_NUMBER`).

Acceptance checks: 6 rows; the first is ProductLine = Gear Oil, Month = 2024-11-01, Charged = 114740.52, AtList = 120532, Variance = -5791.48, RealizationPct = 95.20.

**Reference answer**

```sql
WITH ph AS (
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
ORDER BY RealizationPct;
```

**Result on the full data:** 6 rows; the first 5:

| ProductLine | Month | Charged | AtList | Variance | RealizationPct |
|---|---|---|---|---|---|
| Gear Oil | 2024-11-01 | 114740.52 | 120532 | -5791.48 | 95.20 |
| Transmission Fluid | 2024-10-01 | 8615.60 | 9044 | -428.40 | 95.26 |
| Turbine Oil | 2024-10-01 | 53386.10 | 55883 | -2496.90 | 95.53 |
| Compressor Oil | 2024-12-01 | 1230.92 | 1283.40 | -52.48 | 95.91 |
| Hydraulic Oil | 2024-11-01 | 18538.06 | 19239.60 | -701.54 | 96.35 |
