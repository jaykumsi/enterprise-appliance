# Maple & Main Distribution: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole Maple & Main Distribution source system, not only the five course tables: the pickup stations and sorting hubs, customer addresses and the route of every shipment, carrier fleets, drivers and rate cards, doorstep delivery attempts, monthly carrier invoices, package claims, delivery ratings and the shipment status history. They are the questions a parcel network answers every week: which packages are late and why, what a shipment really costs against what it is charged, whether the carrier bills reconcile, and which carriers, hubs and drivers need attention. Read the [full data dictionary](../../lakehouse/README.md) first. Rules the answers rely on: `ShipmentCategory` A = standard, B = express, C = freight; `DeclaredPackages` equals the package rows; Closed shipments are delivered, Open in transit, Pending picked up and waiting for linehaul; `TrackingEvents` is append-only (take the latest scan, do not count scans as packages) and scans join to `Hubs` by `LocationName` = `HubName`; a package is late when its Delivered scan falls after `PromisedDate`; the rated cost of a package is `BaseCharge` + `PerKgCharge` × `WeightKg` from its carrier's rate band (from inclusive, to exclusive); carrier invoices bill the Closed shipments of the month at their `FreightCharge`.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 16 tables of the `retail_logistics` schema with 4,226 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `Hubs`, `CustomerAddresses`, `ShipmentDestinations`, `Vehicles`, `Drivers`, `DeliveryAttempts`, `CarrierRates`, `CarrierInvoices`, `PackageClaims`, `DeliveryRatings`, `ShipmentStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### RETAIL_LOGISTICS-FULL-B01: Carriers, fleets and drivers

*Carriers*

Per `ServiceLevel`: carriers, vehicles, total fleet capacity in kg and drivers. Count vehicles and drivers per carrier first so the two do not multiply each other.

### RETAIL_LOGISTICS-FULL-B02: Hubs by type and region

*Network*

Count the hubs per `Region` and `HubType`, with the number of states.

### RETAIL_LOGISTICS-FULL-B03: Shipments by status and category

*Shipments*

Count the shipments, declared packages and total `FreightCharge` per `Status` and category, with the category shown as Standard (A), Express (B) or Freight (C).

### RETAIL_LOGISTICS-FULL-B04: Packages by weight band

*Packages*

Put the packages into the rate-card bands `0-10 kg`, `10-30 kg` and `30+ kg` (from inclusive, to exclusive): packages, total weight and the heaviest package.

### RETAIL_LOGISTICS-FULL-B05: Scans by status

*Tracking*

Per `EventStatus` in `TrackingEvents`: scans, distinct packages, and the first and last `ScanTime`.

### RETAIL_LOGISTICS-FULL-B06: Doorstep attempts

*Deliveries*

Per `AttemptOutcome`: attempts, packages and drivers involved.

### RETAIL_LOGISTICS-FULL-B07: Claims by type and status

*Claims*

Per `ClaimType` and `ClaimStatus`: claims and total `ClaimAmount`.

### RETAIL_LOGISTICS-FULL-B08: Rating distribution

*Ratings*

Per `Rating` with its `RatingComment`: ratings and their share of all ratings in percent (one decimal).

### RETAIL_LOGISTICS-FULL-B09: The rate card

*Rates*

Per weight band of `CarrierRates`: carriers, and the lowest and highest `BaseCharge` and `PerKgCharge`.

### RETAIL_LOGISTICS-FULL-B10: Shipments per month

*Shipments*

Per month of `ShipDate` (its first day, with `DATEFROMPARTS`): shipments, packages and freight.

### RETAIL_LOGISTICS-FULL-B11: Addresses per region

*Customers*

Per customer `Region`: customers, how many also have a Billing address and the distinct states of their Delivery address.

### RETAIL_LOGISTICS-FULL-B12: Drivers by hire year

*Drivers*

Count the drivers per year of `HireDate`, with the number of carriers they work for.

### RETAIL_LOGISTICS-FULL-B13: Carrier invoices per month

*Billing*

Per `InvoiceMonth`: invoices, shipments billed and the amount.

### RETAIL_LOGISTICS-FULL-B14: Workflow transitions

*Status history*

Count the rows of `ShipmentStatusHistory` per transition (`FromStatus` → `ToStatus`, `(new)` when the from-status is NULL), with the first and last `ChangedAt`.

### RETAIL_LOGISTICS-FULL-B15: Busiest pickup stations

*Network*

From `ShipmentDestinations`: shipments per origin hub. Return the ten busiest with their city and region.

## Intermediate

### RETAIL_LOGISTICS-FULL-I01: Declared packages against package rows

*Reconciliation*

Count the package rows per shipment first, then compare with `DeclaredPackages`. Per `Status`: shipments, declared, rows, mismatches and the total weight.

### RETAIL_LOGISTICS-FULL-I02: The latest scan of every package

*Tracking*

Use `ROW_NUMBER` to keep only the latest scan of each package, then count the packages per shipment `Status` and latest scan status.

### RETAIL_LOGISTICS-FULL-I03: Late packages by category

*On time*

A package is late when its Delivered scan falls on a day after `PromisedDate`. Per category: delivered packages, late ones and the late share in percent (one decimal), and the promised days after ship date.

### RETAIL_LOGISTICS-FULL-I04: Transit time by category

*On time*

For delivered packages: per category, the average, shortest and longest hours from the PickedUp scan to the Delivered scan (one decimal).

### RETAIL_LOGISTICS-FULL-I05: Freight charged against rated cost

*Costs*

Rate every package with its carrier's rate band (`BaseCharge + PerKgCharge × WeightKg`), sum it per shipment, and compare with `FreightCharge`. Per category: shipments, freight, rated cost and the markup (freight / rated cost, two decimals).

### RETAIL_LOGISTICS-FULL-I06: Reconciling the carrier invoices

*Billing*

Rebuild the invoices from the Closed shipments (count and `FreightCharge` per carrier and ship month) and match them to `CarrierInvoices`. Per invoice month: invoices, the amount billed, the amount rebuilt and the invoices that do not match.

### RETAIL_LOGISTICS-FULL-I07: Failed attempts and redelivery

*Deliveries*

Join each failed attempt to the Delivered attempt of the same package. Per failed outcome: attempts, those redelivered the next day, and those redelivered by the same driver.

### RETAIL_LOGISTICS-FULL-I08: Claims per carrier

*Claims*

Per carrier with claims: claims, the amount claimed, the amount approved and the packages it carried. Count the packages per carrier separately. Return the ten with the most claimed.

### RETAIL_LOGISTICS-FULL-I09: Shipments that cross regions

*Network*

Compare the region of the origin pickup station with the customer's region. Per customer region: shipments, those picked up in the same region and the share in percent (one decimal).

### RETAIL_LOGISTICS-FULL-I10: Ratings by category

*Ratings*

Per category: rated shipments, the average rating (two decimals), and the 1- and 2-star ratings.

### RETAIL_LOGISTICS-FULL-I11: Customers by shipments

*Customers*

Bucket the customers by number of shipments: `0`, `1`, `2-3`, `4+`. Per bucket: customers and their freight.

### RETAIL_LOGISTICS-FULL-I12: Driver workload

*Drivers*

Per driver: attempts, delivered and failed attempts, with the carrier. Return the ten drivers with the most attempts.

### RETAIL_LOGISTICS-FULL-I13: Hours in each status

*Status history*

Pivot the status history to one row per shipment. Per category, for Closed shipments: shipments, average hours Pending → Open and Open → Closed (one decimal).

### RETAIL_LOGISTICS-FULL-I14: Sorting hub throughput

*Network*

Join the InTransit scans to `Hubs` by name: per sorting hub, the scans and the distinct shipments. Return the ten busiest.

### RETAIL_LOGISTICS-FULL-I15: In transit at year end

*Open work*

For every Open shipment: reference, category, carrier, packages, and the days from its first InTransit scan to 2024-12-31. Order by days, longest first.

## Advanced

### RETAIL_LOGISTICS-FULL-A01: Do the claims follow the rules?

*Audit*

Lost claims are only allowed on packages with no Delivered scan, Late claims only on packages delivered after the promised date. Per claim type: claims, those on an undelivered package, those on a late package, and the claims that break the rule.

### RETAIL_LOGISTICS-FULL-A02: Best carriers per service level

*Ranking*

Per carrier: delivered packages and the on-time share. Rank the carriers inside their service level with `RANK()` by on-time share (ties: more packages first), only carriers with at least 5 delivered packages, and return the top two of each level.

### RETAIL_LOGISTICS-FULL-A03: Monthly freight with growth

*Trends*

Per ship month: freight of Closed and Open shipments, the running total with `SUM() OVER` and the change from the previous month in percent with `LAG` (one decimal).

### RETAIL_LOGISTICS-FULL-A04: Days between shipments

*Customers*

Use `LAG` for the days between each customer's consecutive shipments. Per customer region: customers with a repeat shipment, average gap (one decimal), shortest and longest.

### RETAIL_LOGISTICS-FULL-A05: Scan completeness

*Tracking*

For every package, check which of the three scans it has. Per shipment `Status`: packages, and those with a PickedUp, an InTransit and a Delivered scan. Pending packages should have only the pickup, Open ones no delivery.

### RETAIL_LOGISTICS-FULL-A06: How late were the late packages?

*On time*

For delivered packages, count the days late (Delivered scan date − `PromisedDate`, 0 when on time) and pivot them by category: `On time`, `1 day`, `2 days`, `3+ days`.

### RETAIL_LOGISTICS-FULL-A07: Do failed attempts hurt ratings?

*Ratings*

Mark each rated shipment by whether any of its packages had a failed doorstep attempt and whether any was late. Per combination: rated shipments and the average rating (two decimals). Aggregate per shipment first.

### RETAIL_LOGISTICS-FULL-A08: Late share by month and category

*On time*

Pivot the late share in percent (one decimal) of delivered packages by month of the Delivered scan (rows) and category (columns).

### RETAIL_LOGISTICS-FULL-A09: Shipments priced well above their category

*Costs*

Using the rated cost per shipment, list the shipments whose markup (freight / rated cost) is more than 0.10 above the average markup of their category. Return reference, category, carrier, freight, rated cost and markup (two decimals), highest markup first.

### RETAIL_LOGISTICS-FULL-A10: Claims worth more than the freight

*Claims*

Compare every claim with the `FreightCharge` of its shipment. Per claim type: claims, the amount claimed, the claims larger than the freight of the whole shipment, and the largest claim-to-freight ratio (two decimals).

### RETAIL_LOGISTICS-FULL-A11: Customer freight quartiles

*Customers*

Split the customers with shipments into four groups by freight with `NTILE(4)` (1 = highest). Per quartile: customers, freight, its share in percent (one decimal) and average shipments (two decimals).

### RETAIL_LOGISTICS-FULL-A12: Driver experience and failed attempts

*Drivers*

Measure each attempt's driver tenure in whole years at the attempt (`DATEDIFF(year, HireDate, AttemptAt)`, which counts year boundaries) and bucket it: `0-2`, `3-5`, `6-8`, `9+`. Per bucket: attempts, failed ones and the failed share in percent (one decimal).

### RETAIL_LOGISTICS-FULL-A13: When customers rate

*Ratings*

Per rating: ratings, and the average and longest hours from the shipment's Closed status change to `RatedAt` (one decimal).

### RETAIL_LOGISTICS-FULL-A14: Days without deliveries

*Calendar*

Build every day of 2024 with a recursive CTE, count the Delivered scans per day, and return per month: days, days with no delivery and the busiest day's deliveries. (In SQL Server add `OPTION (MAXRECURSION 366)`.)

### RETAIL_LOGISTICS-FULL-A15: Promises that fall on a weekend

*On time*

Find the weekday of `PromisedDate` without relying on `DATEFIRST`: 2024-01-01 is a Monday, so `DATEDIFF(day, '2024-01-01', PromisedDate) % 7` is 5 on Saturday and 6 on Sunday. For delivered packages: per category and weekend/weekday promise, packages and the late share in percent (one decimal).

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

### RETAIL_LOGISTICS-FULL-E02: A carrier scorecard

*Carriers*

One row per carrier that delivered at least 5 packages: `CarrierName`, `ServiceLevel`, `Shipments`,
`Freight`, `Delivered` (packages), `OnTimePct` (one decimal), `FailedAttemptPct` (failed / all attempts, one
decimal), `ClaimsApproved` (amount), `AvgRating` (two decimals, NULL when not rated), `ActiveDrivers` (drivers with an
attempt) and `Drivers`. Score = `OnTimePct` − 2 × `FailedAttemptPct` − `ClaimsApproved` / 50, and return the ten
lowest scores (the carriers to review first). Aggregate each source separately.

Acceptance checks: 10 rows; the first is CarrierName = Juniper Hill Freight Lines, ServiceLevel = Freight, Shipments = 4, Freight = 495.53, Delivered = 5, OnTimePct = 40, FailedAttemptPct = 28.6, ClaimsApproved = 365.43, AvgRating = 4, ActiveDrivers = 3, Drivers = 3, Score = -24.45.

### RETAIL_LOGISTICS-FULL-E03: Customer 360

*Customers*

Create the view `retail_logistics.vw_Customer360` with **one row per customer** (all 100):
`CustomerCode`, `CustomerName`, `Region`, `DeliveryState`, `HasBilling`, `Shipments`, `Packages`, `Freight`,
`OpenShipments` (Open or Pending), `LatePackages`, `Claims`, `ClaimedAmount`, `Ratings`, `AvgRating` (two decimals),
`FirstShipment` and `LastShipment`. Then query it: per `Region`, customers, those without shipments, freight, the
late share of their delivered packages in percent (one decimal) and the claims.

Acceptance checks: the view has 100 rows; the query returns 4 rows, and the first one is: Region = South, Customers = 36, NoShipments = 5, Freight = 8968.77, LatePct = 23.1, Claims = 13.

### RETAIL_LOGISTICS-FULL-E04: A hub scorecard

*Network*

One row per hub (all 50): `HubName`, `HubType`, `Region`, `Pickups` (packages picked up there),
`SortScans` (InTransit scans there), `PackagesThrough` (distinct packages scanned there), `LateThrough` (of those,
packages later delivered late), `LatePct` (one decimal, NULL when none delivered) and `Claims` (claims on packages
scanned there). Flag it `Review` when its late share is at least 35% with 10 or more delivered packages through it,
else `OK`. Return the flagged hubs, highest late share first.

Acceptance checks: 14 rows; the first is HubName = Chicago pickup station, HubType = Pickup, Region = North, Pickups = 17, SortScans = 0, PackagesThrough = 17, LateThrough = 7, LatePct = 46.7, Claims = 1, Flag = Review.

### RETAIL_LOGISTICS-FULL-E05: Carrier bills against the rate card

*Margin*

The carriers bill the Closed shipments at their `FreightCharge`. Finance wants, per month, how far the
bills sit above what the rate card says those shipments should cost: `Billed` (carrier invoices), `RatedCost` (rated
cost of the Closed shipments shipped that month), `ClaimsPaid` (approved claims by claim month, which the carriers
pay back), `Gap` (billed − rated cost − claims paid) and `GapPct` (gap / billed, one decimal), plus the running gap
with `SUM() OVER`. Build the month list from all three sources.

Acceptance checks: 13 rows; the first is Month = 2024-01-01, Billed = 2677.66, RatedCost = 1012.09, ClaimsPaid = 1222.06, Gap = 443.51, GapPct = 16.6, RunningGap = 443.51.
