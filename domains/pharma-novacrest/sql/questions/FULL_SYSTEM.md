# Novacrest Pharmaceuticals: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole Novacrest source system, not only the five course tables: active ingredients and product formulations, product details and shelf life, warehouse staff, quality-control tests, QA batch releases and recalls, customers with their sales orders and order lines, weekly warehouse temperature logs and the batch status history. They are the questions a pharmaceutical quality and supply team answers every week: is every released batch fully tested, what is quarantined, how much stock is short-dated, were orders picked first-expired-first-out, which warehouses had temperature excursions. Read the [full data dictionary](../../lakehouse/README.md) first. Rules the answers rely on: `BatchType` A = scheduled run, B = contract run, C = small run; `BatchCost` = `PackCount` × the product's `StandardCost`; Closed batches passed all four QC tests and have a QA release signed by a QA Manager; `ExpiryDate` = `ManufactureDate` + the product's `ShelfLifeMonths`, with the day capped at the 28th; only released batches hold inventory (snapshot of 2025-01-10); recalled stock is quarantined and never picked; sales orders run from 11 January to 31 March 2025; `IsExcursion` means the temperature was outside 15–25 °C.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 17 tables of the `pharma` schema with 6,443 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `ActiveIngredients`, `ProductFormulations`, `ProductDetails`, `Employees`, `QualityTests`, `BatchReleases`, `Recalls`, `Customers`, `SalesOrders`, `SalesOrderLines`, `TemperatureLogs`, `BatchStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### PHARMA-FULL-B01: Suppliers per region

*Suppliers*

Count the suppliers per `Region`, largest first.

### PHARMA-FULL-B02: Warehouse capacity

*Warehouses*

Return the number of warehouses, their total `Capacity` and the smallest, largest and average capacity (no decimals).

### PHARMA-FULL-B03: Batches by status and type

*Batches*

Per `Status` and `BatchType` (A = Scheduled, B = Contract, C = Small): batches, packs and cost.

### PHARMA-FULL-B04: Therapeutic classes

*Ingredients*

Per `TherapeuticClass` in `ActiveIngredients`: ingredients and whether they need a prescription. Order by class.

### PHARMA-FULL-B05: Strengths per ingredient

*Formulations*

Join `ProductFormulations` to `ActiveIngredients`: per ingredient, the number of products and the strengths offered (`STRING_AGG` of `StrengthValue` and `StrengthUnit`, smallest first). Ingredients with more than one product.

### PHARMA-FULL-B06: Shelf life

*Products*

Count the products per `ShelfLifeMonths` in `ProductDetails`, with their average `StandardCost` (two decimals).

### PHARMA-FULL-B07: Staff by job title

*Staff*

Count the employees per `JobTitle` and `EmploymentStatus`.

### PHARMA-FULL-B08: QC tests by type

*Quality*

Per `TestType`: tests, passes, failures, the unit and the specification limits.

### PHARMA-FULL-B09: The recall register

*Recalls*

List the recalls with the `BatchCode`, product name, `RecallDate`, `RecallClass`, `Reason` and `RecallStatus`, oldest first.

### PHARMA-FULL-B10: Customers by type

*Customers*

Count the customers per `CustomerType` and the number of states they are in.

### PHARMA-FULL-B11: Orders per month and status

*Sales*

Count the sales orders per month of `OrderDate` and `OrderStatus`.

### PHARMA-FULL-B12: Temperature excursions per month

*Cold chain*

Per month of `ReadingAt` in 2024: readings, excursions, and the lowest and highest temperature.

### PHARMA-FULL-B13: Status transitions

*Workflow*

Count the rows of `BatchStatusHistory` per `FromStatus` → `ToStatus`, with NULL shown as `(new)`.

### PHARMA-FULL-B14: Stock per warehouse

*Inventory*

From the `Inventory` snapshot: the ten warehouses holding the most packs, with the number of batches held.

### PHARMA-FULL-B15: Releases per month

*Releases*

Count the QA releases per month of `ReleaseDate`, with the earliest and latest expiry date released.

## Intermediate

### PHARMA-FULL-I01: Batch cost

*Data quality*

`BatchCost` must equal `PackCount` × the product's `StandardCost`. Return the batches checked and the number that differ.

### PHARMA-FULL-I02: Order value by customer type

*Sales*

Per `CustomerType`: orders, lines, packs and value (`QuantityPacks * UnitPrice`) of Shipped orders.

### PHARMA-FULL-I03: Batches not released

*Releases*

Use `NOT EXISTS` to count the batches without a QA release per `Status`, with their packs.

### PHARMA-FULL-I04: Failed tests

*Quality*

List the failed QC tests with `BatchCode`, product, `TestType`, `ResultValue`, the limits and how far outside the limits the result is (positive number).

### PHARMA-FULL-I05: Manufacture to release

*Releases*

For released batches, per run type: batches and the average, shortest and longest days from `ManufactureDate` to `ReleaseDate`.

### PHARMA-FULL-I06: Stock by therapeutic class

*Inventory*

Per `TherapeuticClass`: packs on hand and their value at standard cost. Join `Inventory` → `Batches` → `ProductFormulations` → `ActiveIngredients`.

### PHARMA-FULL-I07: Prescription and OTC sales by customer type

*Sales*

Pivot the value of Shipped order lines by `CustomerType` (rows) into `Rx` and `OTC` columns (from `RequiresPrescription`) with conditional aggregation, plus the Rx share in percent (one decimal).

### PHARMA-FULL-I08: Warehouse fill

*Warehouses*

Per warehouse: packs on hand, `Capacity` and fill in percent (two decimals). The ten fullest.

### PHARMA-FULL-I09: Warehouses with repeated excursions

*Cold chain*

List the warehouses with two or more temperature excursions in 2024, with the excursions, the lowest and highest temperature recorded and the date of the last excursion.

### PHARMA-FULL-I10: Site directors and their teams

*Staff*

Join `Employees` to itself: per Site Director, the warehouse, the number of direct reports and how many of them are QA staff (`JobTitle` starting with `QA`). The ten largest teams.

### PHARMA-FULL-I11: Gross margin by product

*Sales*

For Shipped lines, per product: packs, revenue, cost at `StandardCost` and the gross margin in percent (one decimal). The ten products with the most revenue.

### PHARMA-FULL-I12: Supplier activity

*Suppliers*

The ten suppliers with the most batches: region, batches, packs, cost and released batches.

### PHARMA-FULL-I13: Cancelled orders

*Sales*

Per `CustomerType`: orders, cancelled orders, the cancellation rate in percent (one decimal) and the value of the cancelled lines.

### PHARMA-FULL-I14: Short-dated sales

*Expiry*

Customers dislike stock with little shelf life left. Per `CustomerType`: order lines, and the lines whose batch expires less than 12 months after the order date, with their share (one decimal).

### PHARMA-FULL-I15: Cold and hot excursions by quarter

*Cold chain*

Per quarter of 2024 (`DATEPART(quarter, ...)`): readings, excursions below 15 °C, excursions above 25 °C, the average temperature and the average humidity (one decimal each).

## Advanced

### PHARMA-FULL-A01: Release audit

*Quality*

Audit every QA release: (1) the batch passed all four test types, with no failed test; (2) the release date is on or after the last test; (3) the signer is a QA Manager. Return the releases checked and the breaks of each rule.

### PHARMA-FULL-A02: Expiry date rule

*Expiry*

`ExpiryDate` is `ManufactureDate` + `ShelfLifeMonths`, with the day of the month capped at 28. Count the releases whose expiry differs from (a) the plain `DATEADD(month, ...)` and (b) the capped rule, built with `DATEFROMPARTS`.

### PHARMA-FULL-A03: Tests by analysts not employed at the time

*Data quality*

A QC result is only valid if the analyst was employed on the test date. Find the tests run before the analyst's `HireDate` or after their `TerminationDate`. Per analyst with such tests: name, hire and termination dates, tests before hire and tests after termination.

### PHARMA-FULL-A04: Quarantined stock

*Recalls*

For each recall: the warehouses still holding the batch, the packs quarantined, their value at standard cost, and the order lines that picked the batch (must be 0).

### PHARMA-FULL-A05: Allocated against counted stock

*Inventory*

Shipped and Open order lines draw on the counted stock of the batch at the order's warehouse. Per batch and warehouse with orders: on hand, allocated (Shipped + Open packs), remaining. Return the number of batch-warehouse pairs, those over-allocated (must be 0) and those fully used up, and the total remaining.

### PHARMA-FULL-A06: Stock by months to expiry

*Expiry*

As of the count date 2025-01-10, put the packs on hand into buckets by months left to expiry: `< 12`, `12-17`, `18-23`, `24+` (use `DATEDIFF(month, ...)`). Exclude recalled batches. Per bucket: batches, packs and value at cost, in bucket order.

### PHARMA-FULL-A07: Stock exposed to excursions

*Cold chain*

Quality must review stock held in a warehouse that had a temperature excursion in the fourth quarter of 2024. Per such warehouse: excursions in Q4, batches held, packs and value at cost. Aggregate the excursions and the stock separately.

### PHARMA-FULL-A08: Time in each status

*Workflow*

Pivot `BatchStatusHistory` to one row per batch. For Closed batches, per run type: the average hours Pending → Open and Open → Closed (one decimal).

### PHARMA-FULL-A09: Weekly shipped value with a running total

*Sales*

Number the weeks of Q1 2025 from Monday 30 December 2024 (week 1 = 30 Dec to 5 Jan): week = `FLOOR(DATEDIFF(day, '2024-12-30', OrderDate) / 7.0) + 1`. Per week: the first order day, Shipped order value and the running total for the quarter.

### PHARMA-FULL-A10: Top two products per therapeutic class

*Sales*

Rank the products inside their `TherapeuticClass` by Shipped value with `DENSE_RANK` and return the top two of each class.

### PHARMA-FULL-A11: Days between orders

*Customers*

With `LAG`, the days between consecutive orders of the same customer (any status). Per `CustomerType`: customers with two or more orders, the average gap (one decimal) and the shortest gap.

### PHARMA-FULL-A12: Near misses

*Quality*

A passing result close to a limit is a warning sign. The margin is the distance to the limit as a percent of the specification width (`UpperLimit - LowerLimit`). Tests with `LowerLimit = 0` (Content Uniformity, Microbial Limits) are one-sided: lower is better, so only the upper limit counts; the others use the nearest limit. Return the ten passed tests with the smallest margin, with batch, test type, result and margin (two decimals).

### PHARMA-FULL-A13: The reporting chain with a recursive CTE

*Staff*

Walk the management chain with a recursive CTE, starting from the Site Directors (level 1). Per level: employees and the job titles found there (`STRING_AGG` of distinct titles via a grouped subquery).

### PHARMA-FULL-A14: Thinnest stock after Q1 orders

*Inventory*

Per warehouse and product that received orders: packs counted (non-recalled batches of the product at that warehouse), packs taken by Shipped and Open orders, packs left and the share left in percent (one decimal). Aggregate stock and orders separately at the warehouse-product level. Return the ten pairs with the smallest share left.

### PHARMA-FULL-A15: First-expired-first-out (FEFO)

*Inventory*

Warehouses should pick the batch that expires first. For each order line, check whether the same warehouse held another non-recalled batch of the **same product** that expires earlier. Per order status: lines and lines that broke FEFO, with the share (one decimal).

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

### PHARMA-FULL-E02: A warehouse scorecard

*Warehouses*

One row per warehouse (all 50): `Capacity`, `PacksOnHand`, `FillPct` (two decimals), `Excursions` (2024),
`MaxTempC`, `ActiveStaff`, `QAStaff` (active QA Analysts and QA Managers), `OrdersShipped`, `ShippedValue`,
`QuarantinedPacks` (stock of recalled batches) and a `Flag`: `Quarantine` when it holds recalled stock, else
`Cold chain` with 2 or more excursions, else `No QA` without active QA staff, else `OK`. Return the flagged
warehouses, in flag order, then by shipped value.

Acceptance checks: 19 rows; the first is WarehouseName = Portland Regional Medicine Depot, Capacity = 30000, PacksOnHand = 1452, FillPct = 4.84, Excursions = 1, MaxTempC = 23.4, ActiveStaff = 4, QAStaff = 0, OrdersShipped = 8, ShippedValue = 7162.55, QuarantinedPacks = 52, Flag = Quarantine.

### PHARMA-FULL-E03: Supplier quality ranking

*Suppliers*

Rank the suppliers by quality. Per supplier: `Batches`, `TestedBatches`, `FirstPassYield` (percent of
tested batches with no failed test, one decimal), `FailedTests`, `AvgDaysToRelease` (one decimal), `Recalls` and
`NearMisses` (passed tests within 10% of the specification width from a limit, upper limit only for one-sided
tests). Score = `FirstPassYield` − 20 ×
`Recalls` − 2 × `NearMisses`. Return the ten **worst** suppliers, worst first.

Acceptance checks: 10 rows; the first is SupplierName = Maple Ridge Pharmaceuticals, Batches = 5, TestedBatches = 5, FirstPassYield = 80, FailedTests = 1, AvgDaysToRelease = 8.5, Recalls = 1, NearMisses = 1, Score = 58.

### PHARMA-FULL-E04: Available to promise

*Inventory*

Sales wants to know what can still be promised. Per product: `OnHand` (released, non-recalled stock in the
snapshot), `Quarantined` (recalled stock), `Shipped` and `OpenAllocated` (order packs from the non-recalled stock),
`Available` = `OnHand` − `Shipped` − `OpenAllocated`, the Q1 2025 shipping rate per month (shipped / 3, one decimal)
and `MonthsOfSupply` = `Available` / rate (one decimal, NULL when nothing shipped). Return the ten products with the
least supply (NULLs last).

Acceptance checks: 10 rows; the first is ProductCode = PH-00032, ProductName = Rosuvastatin 10mg tablet - 30 count, OnHand = 829, Quarantined = 0, Shipped = 478, OpenAllocated = 123, Available = 228, ShippedPerMonth = 159.3, MonthsOfSupply = 1.4.

### PHARMA-FULL-E05: A customer 360 view

*Customers*

Create the view `pharma.vw_Customer360` with **one row per customer** (all 80): `CustomerName`,
`CustomerType`, `State`, `Orders`, `ShippedOrders`, `ShippedValue`, `OpenValue`, `CancelledOrders`, `RxShare` (percent
of shipped value that is prescription, one decimal), `Products` (distinct products ordered), `ShortDatedLines` (lines
with less than 12 months to expiry at order date), `FirstOrder` and `LastOrder`. Then query it: per `CustomerType`,
customers, customers without an order, shipped value, open value and the average Rx share.

Acceptance checks: the view has 80 rows; the query returns 4 rows, and the first one is: CustomerType = Pharmacy, Customers = 20, NoOrders = 0, ShippedValue = 43222.21, OpenValue = 4087.74, AvgRxShare = 39.9, ViewRows = 80.
