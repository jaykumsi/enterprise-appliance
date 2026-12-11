# Permian Ridge Energy: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole Permian Ridge source system, not only the five course tables: site details and storage capacity, the carrier fleet and drivers with the vehicle and driver of every shipment, product specs and quarterly list prices, where each shipment was delivered, customer invoices and the payments received, the inventory snapshot of 1 January 2025, safety incidents and the shipment status history. They are the questions a lubricants distributor answers every week: shipment values that must reconcile, price realization against list, fleet use, receivables and credit exposure, stock cover and site safety. Read the [full data dictionary](../../lakehouse/README.md) first. Rules the answers rely on: `ShipmentType` A = contract delivery, B = spot delivery, C = terminal transfer (to another site, not a customer); `ShipmentValue` is the sum of its lines and `UnitCount` the sum of quantities (containers); only Closed shipments are delivered; each shipment gets the smallest vehicle of its carrier that can hold the containers; invoices are raised on delivery for customer shipments with `DueDate` = `InvoiceDate` + the customer's `PaymentTermsDays`.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 18 tables of the `oil` schema with 3,578 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `SiteDetails`, `Customers`, `ShipmentDeliveries`, `Vehicles`, `Drivers`, `ShipmentAssignments`, `ProductSpecs`, `ProductPriceHistory`, `SiteInventory`, `Invoices`, `InvoicePayments`, `SafetyIncidents`, `ShipmentStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### OIL-FULL-B01: Sites by region and type

*Sites*

Join `Sites` to `SiteDetails`: per `Region` and `SiteType`, the number of sites and their total `StorageCapacityContainers`. Order by region and type.

### OIL-FULL-B02: The vehicle fleet

*Fleet*

Per `VehicleType`: vehicles, capacity in containers, and the oldest, newest and average `ModelYear` (one decimal).

### OIL-FULL-B03: Drivers by licence

*Fleet*

Count the drivers per `LicenseClass` and `HazmatEndorsed`, with the earliest and latest `HireDate`.

### OIL-FULL-B04: Product lines

*Products*

From `ProductSpecs`: per `ProductLine`, the number of products, the number of grades and the smallest and largest `PackSizeLitres`.

### OIL-FULL-B05: Shipments by status and type

*Shipments*

Count the shipments and total `ShipmentValue` per `Status` and type, with the type shown as Contract (A), Spot (B) or Transfer (C).

### OIL-FULL-B06: Customers by industry

*Customers*

Per `Industry`: customers, total `CreditLimit` and the average `PaymentTermsDays` (one decimal). Largest credit first.

### OIL-FULL-B07: Invoices by status

*Invoices*

Count the invoices and total `InvoiceAmount` per `InvoiceStatus`.

### OIL-FULL-B08: Payments by method

*Payments*

Per `PaymentMethod` in `InvoicePayments`: payments, amount and the largest single payment.

### OIL-FULL-B09: Incidents by category and severity

*Safety*

Per `Category` and `Severity` in `SafetyIncidents`: incidents and lost work days. Order by category and severity.

### OIL-FULL-B10: A product's list price through the year

*Prices*

Show the quarterly list prices of the product `LUBE-00003` from `ProductPriceHistory`, with the product name, oldest first, and its current `PricePerUnit` from `Products` on every row.

### OIL-FULL-B11: Containers on hand per site

*Inventory*

From the `SiteInventory` snapshot: the ten sites with the most containers on hand, with the number of products stocked.

### OIL-FULL-B12: Monthly shipments

*Shipments*

Per month of `ShipDate`: shipments, containers (`UnitCount`) and value. Show the month as its first day.

### OIL-FULL-B13: Delivery condition

*Deliveries*

Count the rows of `ShipmentDeliveries` per `DeliveryCondition` (show NULL as `Not delivered`), with how many go to a customer and how many to another site.

### OIL-FULL-B14: Status transitions

*Workflow*

Count the rows of `ShipmentStatusHistory` per `FromStatus` → `ToStatus`, with NULL shown as `(new)`.

### OIL-FULL-B15: Inactive carriers

*Carriers*

List the carriers whose `Active` flag is off, with their code and the number of vehicles and drivers they still have on file.

## Intermediate

### OIL-FULL-I01: Headers agree with their lines

*Data quality*

`ShipmentValue` must equal the sum of `Quantity * PricePerUnit` of the shipment's lines and `UnitCount` the sum of `Quantity`. Return the shipments checked and the number that break each rule.

### OIL-FULL-I02: Volume shipped in litres

*Products*

Containers come in pack sizes. Per `ProductLine`: containers shipped, litres shipped (`Quantity * PackSizeLitres`) and value, on all shipments. Most litres first.

### OIL-FULL-I03: Carriers without shipments

*Carriers*

Use `NOT EXISTS` to list the carriers that carried no shipment in 2024, with their `Active` flag.

### OIL-FULL-I04: Where shipments go

*Deliveries*

Join `Shipments` to `ShipmentDeliveries`. Per shipment type: deliveries to a customer, deliveries to another site, and how many break the rule (transfers must go to a site, contract and spot to a customer).

### OIL-FULL-I05: Transit time

*Deliveries*

For delivered shipments: per type, the average, shortest and longest hours from `DispatchedAt` to `DeliveredAt` (average with one decimal).

### OIL-FULL-I06: Top customers by invoiced value

*Customers*

The ten customers with the highest invoiced amount, with `Industry`, `CreditLimit`, invoices and amount.

### OIL-FULL-I07: Paid and open per invoice status

*Receivables*

Per `InvoiceStatus`: invoices, amount invoiced, amount paid (from `InvoicePayments`) and the open balance. Aggregate the payments per invoice first.

### OIL-FULL-I08: Vehicle fill rate

*Fleet*

Join `ShipmentAssignments` to `Vehicles` and `Shipments`. Per `VehicleType`: shipments, average containers and the average fill rate (`UnitCount / CapacityContainers`) in percent (one decimal).

### OIL-FULL-I09: Busiest drivers

*Fleet*

The ten drivers with the most shipments: full name (`CONCAT`), carrier, licence class and shipments.

### OIL-FULL-I10: Incidents per site type

*Safety*

Per `SiteType`: sites, sites with at least one incident, incidents, lost work days and incidents per site (two decimals). Start from `SiteDetails` so sites without incidents count.

### OIL-FULL-I11: Damage by carrier

*Deliveries*

Per carrier with at least one delivered shipment: deliveries, deliveries with `Minor damage` and the damage rate in percent (one decimal). Only carriers with damage, highest rate first.

### OIL-FULL-I12: Terminal transfer flows

*Network*

Terminal transfers move stock between sites. Count them per origin region → destination region (join `Sites` twice) with the containers moved.

### OIL-FULL-I13: List price change through the year

*Prices*

Per `ProductLine`: the average list price on 2024-01-01 and on 2024-10-01 and the change in percent (one decimal). Use conditional aggregation on `ProductPriceHistory`.

### OIL-FULL-I14: Sites over capacity

*Inventory*

Compare the containers on hand (`SiteInventory`) with `StorageCapacityContainers`. List the sites holding more than their capacity, with the fill in percent (one decimal), fullest first.

### OIL-FULL-I15: Shipments still in progress

*Workflow*

List the Open shipments with their site, carrier, type, value and the days since dispatch as of 2025-01-01, oldest first.

## Advanced

### OIL-FULL-A01: Price realization against list (as-of join)

*Prices*

Each line should be priced near the list price **in effect on the ship date**. Turn `ProductPriceHistory` into ranges with `LEAD(EffectiveDate)` and join every line to the price whose range contains `ShipDate`. Per `ProductLine`: lines, lines at, below and above list, and the average deviation from list in percent (two decimals).

### OIL-FULL-A02: Vehicle and driver rule audit

*Fleet*

Audit `ShipmentAssignments`: (1) the vehicle and (2) the driver belong to the shipment's carrier, (3) the vehicle holds the containers and (4) it is the smallest vehicle of that carrier that does. Return the assignments checked and the breaks of each rule.

### OIL-FULL-A03: Invoice rule audit

*Receivables*

Audit the invoices: `InvoiceAmount` = `ShipmentValue`; `DueDate` = `InvoiceDate` + the customer's `PaymentTermsDays`; `InvoiceDate` = the delivery date; the invoice customer is the delivery customer. Also count the delivered customer shipments that have **no** invoice.

### OIL-FULL-A04: Invoice status follows the payments

*Receivables*

`InvoiceStatus` must follow the cash: Paid when payments sum to the amount, PartiallyPaid when some but less, Unpaid when none. Derive the status from `InvoicePayments` and count the invoices per stored status and derived status.

### OIL-FULL-A05: Who pays late

*Receivables*

For Paid invoices, the payment date is the date of the **last** payment. Per customer `Industry`: paid invoices, how many were paid after the due date, the late share (one decimal) and the average days late of the late ones (one decimal).

### OIL-FULL-A06: Receivables aging

*Receivables*

As of 2024-12-31, put every invoice with an open balance into an aging bucket by days past due: `Not due`, `1-30`, `31-60`, `61-90`, `90+`. Per bucket: invoices and open balance, in bucket order.

### OIL-FULL-A07: Credit exposure

*Receivables*

Per customer: open balance as of today (invoiced − paid), `CreditLimit` and utilization in percent (one decimal). Return the customers with an open balance, highest utilization first.

### OIL-FULL-A08: Running value by site type

*Trends*

Per `SiteType` and month: value shipped and the running total within the site type (`SUM() OVER (PARTITION BY ... ORDER BY ...)`).

### OIL-FULL-A09: Top two sites per region

*Sites*

Rank the origin sites inside their `Region` by value shipped with `DENSE_RANK` and return the top two of each region with their share of the region (one decimal).

### OIL-FULL-A10: Time in each status

*Workflow*

Pivot `ShipmentStatusHistory` to one row per shipment. For delivered shipments, per type: the average hours Pending → Open and Open → Closed (one decimal).

### OIL-FULL-A11: Incident rate per region

*Safety*

Safety teams compare incidents with activity. Per `Region`: shipments dispatched, incidents, lost work days and incidents per 100 shipments (two decimals). Aggregate shipments and incidents separately.

### OIL-FULL-A12: Days between deliveries

*Customers*

With `LAG`, find the days between consecutive deliveries to the same customer. Per `Industry`: customers with two or more deliveries, the average gap and the longest gap in days.

### OIL-FULL-A13: Product mix by region (pivot)

*Products*

Pivot the value shipped by origin `Region` (rows) and `ProductLine` (one column per line: Compressor, Engine, Gear, Hydraulic, Transmission, Turbine) with conditional aggregation, plus a total column.

### OIL-FULL-A14: Months of stock cover

*Inventory*

For each product: containers on hand across all sites, the average containers shipped per month in 2024 (total / 12, one decimal) and the months of cover (on hand / monthly average, one decimal). The ten products with the least cover; products never shipped have no cover figure and go last.

### OIL-FULL-A15: Drivers across vehicle types

*Fleet*

Which drivers drove more than one vehicle type? Per driver with two or more types: name, carrier, the types (`STRING_AGG` in alphabetical order, each once) and shipments.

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

### OIL-FULL-E03: A carrier scorecard

*Carriers*

One row per carrier that carried shipments: `Shipments`, `Value`, `AvgTransitHours` (delivered, one
decimal), `DamagePct` (Minor damage / delivered, one decimal), `FillPct` (average `UnitCount / CapacityContainers` of
the assigned vehicles, one decimal), `DriversUsed`, `VehiclesUsed` and `FleetSize`. Rank them by a score =
`FillPct` − 2 × `AvgTransitHours` / 10 − 5 × `DamagePct` and return the ten best.

Acceptance checks: 10 rows; the first is CarrierName = Juniper Hill Bulk Transport, Shipments = 5, Value = 99226.78, AvgTransitHours = 57, DamagePct = 0, FillPct = 82.3, DriversUsed = 3, VehiclesUsed = 2, FleetSize = 3, Score = 70.93.

### OIL-FULL-E04: A site 360

*Sites*

One row per site (all 50): `SiteName`, `Region`, `SiteType`, `ShipmentsOut`, `ValueOut`, `TransfersIn`
(transfers delivered to it), `OnHand` (inventory snapshot), `Capacity`, `FillPct` (one decimal), `Incidents`,
`LostDays`, and a `Flag`: `Over capacity` when on hand exceeds capacity, else `Safety review` when it has 2 or more
incidents, else `OK`. Aggregate each source separately. Return the flagged sites, over-capacity first, then by fill.

Acceptance checks: 20 rows; the first is SiteName = Detroit Bulk Distribution Depot, Region = North, SiteType = Depot, ShipmentsOut = 5, ValueOut = 111479.35, TransfersIn = 0, OnHand = 5178, Capacity = 2171, FillPct = 238.5, Incidents = 1, LostDays = 0, Flag = Over capacity.

### OIL-FULL-E05: Monthly price realization

*Prices*

Pricing wants a monthly view of what was charged against list. Per ship month and `ProductLine`: value
charged, value at the list price in effect on the ship date (as-of join on `ProductPriceHistory`), the variance
(charged − list) and realization in percent (two decimals). Then keep only the product line and month with the worst
realization of each product line (`ROW_NUMBER`).

Acceptance checks: 6 rows; the first is ProductLine = Gear Oil, Month = 2024-11-01, Charged = 114740.52, AtList = 120532, Variance = -5791.48, RealizationPct = 95.20.
