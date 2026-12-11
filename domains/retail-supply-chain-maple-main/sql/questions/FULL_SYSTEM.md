# Maple & Main Supply Chain: full source system

[Domain guide](../../domain.html) · [Full data dictionary](../../lakehouse/README.md) · [Course table definitions](DOMAIN_GUIDE.md) · [All assignments](README.md)

These questions use the whole Maple & Main Supply Chain source system, not only the course tables: warehouse staff, purchase orders with their lines and goods-in inspections, the approved supplier catalogue, the stores the warehouses supply, the January 2025 cycle counts and the stock movement status history, next to products, recipes, production runs, material usage, stock movements and balances. They are the questions a buy-and-make supply chain answers every week: do the balances reconcile, what did production really consume, are suppliers on time and at contract price, which stock runs out first and which counts are off. Read the [full data dictionary](../../lakehouse/README.md) first. Rules the answers rely on: `MovementCategory` A = receipt, B = dispatch, C = return; `Direction` is IN or OUT and only Closed movements change stock; `OpeningQuantity` + the signed Closed movements = `QuantityOnHand`; `MovementValue` = `MovedUnits` × the product's `UnitCost`; products 1-50 are Bought from outside suppliers, 51-100 are Made in the company plant (supplier 50) from their `BillOfMaterials` recipe and `PlannedCost` is the recipe material cost; `ExpectedDate` = `OrderDate` + the supplier's `LeadTimeDays`; `SystemQuantity` in a cycle count is the balance on hand.

**Setup.** Run [`sql/full/schema_solution.sql`](../full/schema_solution.sql) and then [`sql/full/data_setup.sql`](../full/data_setup.sql) in an empty practice database. That creates all 18 tables of the `retail_supply_chain` schema with 2,775 rows. The course tables have the same rows as `sql/data_setup.sql`, so your other assignments still work on it.

Tables added around the course tables: `Employees`, `PurchaseOrders`, `PurchaseOrderLines`, `QualityInspections`, `SupplierProducts`, `Stores`, `DispatchDestinations`, `CycleCounts`, `StockMovementStatusHistory`.

**50 questions:** 15 Beginner, 15 Intermediate, 15 Advanced, 5 Expert. Beginner uses one idea, Intermediate combines tables, Advanced needs several steps and care with grain and NULLs, and Expert questions are small projects with the expected result stated, so you can check your own answer.

## Beginner

### RETAIL_SUPPLY_CHAIN-FULL-B01: Warehouses and stores per region

*Network*

Per `Region`: warehouses and stores. Count each table separately and join the two counts.

### RETAIL_SUPPLY_CHAIN-FULL-B02: Staff by job title

*Staff*

Per `JobTitle`: employees and how many are Active, OnLeave and Terminated. Order by employees, most first.

### RETAIL_SUPPLY_CHAIN-FULL-B03: Movements by status and category

*Movements*

Count the stock movements, units and value per `Status`, category (Receipt, Dispatch, Return) and `Direction`.

### RETAIL_SUPPLY_CHAIN-FULL-B04: Bought and made products

*Products*

Per `Sourcing`: products, the lowest, highest and average `UnitCost` (two decimals) and the product id range.

### RETAIL_SUPPLY_CHAIN-FULL-B05: Supplier lead times

*Suppliers*

Bucket the suppliers by `LeadTimeDays`: `1 week or less`, `8-14 days`, `15+ days`. Per bucket: suppliers and the products they are approved for in `SupplierProducts`.

### RETAIL_SUPPLY_CHAIN-FULL-B06: Most used materials

*Materials*

Per material: the recipes (`BillOfMaterials` rows) it appears in and its `UnitCost`. Return the ten used in the most recipes.

### RETAIL_SUPPLY_CHAIN-FULL-B07: Production runs by status

*Production*

Per `ProductionStatus`: runs, planned units, planned cost and the first and last `StartDate`.

### RETAIL_SUPPLY_CHAIN-FULL-B08: Purchase orders by status

*Purchasing*

Per `PoStatus`: purchase orders, lines, units ordered and units received. Count the lines per order first.

### RETAIL_SUPPLY_CHAIN-FULL-B09: Goods-in inspections

*Quality*

Per `InspectionResult`: inspections, units sampled, defects found and the defect rate in percent (two decimals).

### RETAIL_SUPPLY_CHAIN-FULL-B10: Movements per month

*Movements*

Per month of `MovementDate` (its first day): movements, units and value, with the category of the month (each month has one).

### RETAIL_SUPPLY_CHAIN-FULL-B11: How many suppliers per product

*Suppliers*

From `SupplierProducts`: count the approved suppliers per Bought product, then the products per number of suppliers.

### RETAIL_SUPPLY_CHAIN-FULL-B12: Stock below reorder level

*Stock*

Per warehouse region: balances, those below their `ReorderLevel` and the units on hand.

### RETAIL_SUPPLY_CHAIN-FULL-B13: Cycle count results

*Counts*

Summarize `CycleCounts`: counts, counts that differ from the system, units over, units short and the net variance (counted − system).

### RETAIL_SUPPLY_CHAIN-FULL-B14: Workflow transitions

*Status history*

Count the rows of `StockMovementStatusHistory` per transition (`(new)` when the from-status is NULL), with the first and last `ChangedAt`.

### RETAIL_SUPPLY_CHAIN-FULL-B15: Stores never supplied

*Stores*

List the stores that never received a dispatch (`DispatchDestinations`), with city and region.

## Intermediate

### RETAIL_SUPPLY_CHAIN-FULL-I01: Do the balances reconcile?

*Reconciliation*

Sum the Closed movements per warehouse and product (+ for IN, − for OUT) and check `OpeningQuantity` + net = `QuantityOnHand`. Per region: balances, opening, net movement, on hand and mismatches.

### RETAIL_SUPPLY_CHAIN-FULL-I02: Movement values at standard cost

*Reconciliation*

Check that every `MovementValue` equals `MovedUnits` × the product's `UnitCost`. Per category and sourcing: movements, value and mismatches.

### RETAIL_SUPPLY_CHAIN-FULL-I03: Planned cost from the recipe

*Production*

Compute each Made product's recipe cost (Σ `QuantityPerUnit` × material `UnitCost`) and check `PlannedCost` = recipe cost × `PlannedUnits` (rounded to cents). Per status: runs and mismatches, and the average ratio recipe cost / product `UnitCost` (three decimals).

### RETAIL_SUPPLY_CHAIN-FULL-I04: Material waste

*Production*

For Completed runs, compare the material used with the recipe (`QuantityPerUnit` × `PlannedUnits`). Per material: runs, planned quantity, used quantity and waste in percent (two decimals). Return the ten materials with the most waste.

### RETAIL_SUPPLY_CHAIN-FULL-I05: Were the receipts on time?

*Purchasing*

Join each received PO line to its receipt movement. Per supplier lead-time bucket (`1 week or less`, `8-14 days`, `15+ days`): lines, lines received after `ExpectedDate`, and the average days late of those (one decimal).

### RETAIL_SUPPLY_CHAIN-FULL-I06: Paying above the contract price

*Purchasing*

Compare each PO line's `UnitCost` with the supplier's `ContractUnitCost` for that product. Per supplier: lines, units ordered and the amount paid above contract (units × difference). Return the ten largest.

### RETAIL_SUPPLY_CHAIN-FULL-I07: Lines below the minimum order

*Purchasing*

List the PO lines that order fewer units than the supplier's `MinOrderUnits`: PO number, status, supplier, SKU, ordered and minimum.

### RETAIL_SUPPLY_CHAIN-FULL-I08: Dispatches by store region

*Dispatch*

Per store region: dispatches, units, value, stores reached and the warehouses that shipped.

### RETAIL_SUPPLY_CHAIN-FULL-I09: How long production runs take

*Production*

For Completed runs: per producing warehouse region, runs, the average days from `StartDate` to `CompletedDate` (one decimal), the shortest and the longest.

### RETAIL_SUPPLY_CHAIN-FULL-I10: Defects per supplier

*Quality*

Per supplier with inspections: inspections, units sampled, defects and the defect rate in percent (two decimals). Return the ten worst.

### RETAIL_SUPPLY_CHAIN-FULL-I11: Warehouse teams

*Staff*

Join `Employees` to itself: per Warehouse Manager, the warehouse, direct reports and the Active ones. Return the ten largest teams.

### RETAIL_SUPPLY_CHAIN-FULL-I12: Hours in each status

*Status history*

Pivot the status history to one row per movement. Per category, for Closed movements: movements, average hours Pending → Open and Open → Closed (one decimal).

### RETAIL_SUPPLY_CHAIN-FULL-I13: Returns not yet booked

*Returns*

Returns (category C) only change stock when Closed. Per status: returns, units and value, and the warehouses waiting for them.

### RETAIL_SUPPLY_CHAIN-FULL-I14: Count accuracy by who counted

*Counts*

Per job title of the counter: counts, counts with a difference, the accuracy in percent (one decimal) and the net variance.

### RETAIL_SUPPLY_CHAIN-FULL-I15: Who inspects the goods

*Quality*

Per job title of the inspector: inspections, defects found and the defect rate in percent (two decimals), and the inspections done by someone not working at the receiving warehouse.

## Advanced

### RETAIL_SUPPLY_CHAIN-FULL-A01: Completed runs with no stock receipt

*Audit*

Every Completed production run should have a receipt movement into its warehouse. Per completion month: Completed runs, runs with a receipt, runs without, and the planned units and cost of those without.

### RETAIL_SUPPLY_CHAIN-FULL-A02: Buying from the cheapest approved supplier

*Purchasing*

For every PO line, rank the approved suppliers of the product by `ContractUnitCost` with `ROW_NUMBER` and find the cheapest. Per PO status: lines, lines placed with the cheapest supplier, and the extra cost of the others at contract prices (units × (their contract − cheapest contract)).

### RETAIL_SUPPLY_CHAIN-FULL-A03: Net stock flow by month

*Trends*

Per month: units in and out of Closed movements, the net, and the running stock change with `SUM() OVER`.

### RETAIL_SUPPLY_CHAIN-FULL-A04: Days between deliveries to a store

*Stores*

Use `LAG` over the dispatches of each store (through `DispatchDestinations`) for the days between consecutive deliveries. Per store region: stores with a repeat delivery, the average gap (one decimal), shortest and longest.

### RETAIL_SUPPLY_CHAIN-FULL-A05: Months of cover

*Stock*

Per product: units on hand (all warehouses), units dispatched in the five dispatch months (June to October) and the months of cover (on hand / monthly dispatch, one decimal). Return the ten products with the least cover.

### RETAIL_SUPPLY_CHAIN-FULL-A06: Materials needed for open production

*Production*

For Planned and InProgress runs, the materials still needed: recipe quantity × planned units minus what has been used so far. Per material: runs, quantity still needed and its cost. Return the ten most expensive.

### RETAIL_SUPPLY_CHAIN-FULL-A07: Do late deliveries have more defects?

*Quality*

Mark each received PO as on time or late (its latest receipt after `ExpectedDate`) and compare the inspections: POs, units sampled, defects and the defect rate in percent (two decimals). Aggregate the receipts per PO first.

### RETAIL_SUPPLY_CHAIN-FULL-A08: Movement value by region and category

*Pivot*

Pivot the Closed movement value by warehouse region (rows) and category (columns Receipt, Dispatch, Return), with the dispatch share of receipts in percent (one decimal).

### RETAIL_SUPPLY_CHAIN-FULL-A09: ABC analysis of dispatched value

*Stock*

Rank the products by Closed dispatch value. With a running `SUM() OVER` share of the total, class them `A` (running share up to 80%), `B` (up to 95%) and `C` (the rest). Per class: products, value and share in percent (one decimal).

### RETAIL_SUPPLY_CHAIN-FULL-A10: Shrinkage by warehouse

*Counts*

Value the cycle count variances at the product `UnitCost`. Per warehouse with a difference: counts, the net units and the net value (negative = missing stock). Return them from the largest loss.

### RETAIL_SUPPLY_CHAIN-FULL-A11: Below reorder with nothing on order

*Stock*

For balances below their reorder level, check whether supply is on the way: units on Confirmed PO lines into that warehouse (Bought) or Planned / InProgress runs for that warehouse (Made). Per sourcing: balances below reorder, those with open supply and those with none. Aggregate the open supply per warehouse and product first.

### RETAIL_SUPPLY_CHAIN-FULL-A12: Receipts week by week

*Calendar*

Build the 22 weeks from Monday 1 January to Sunday 2 June 2024 with a recursive CTE, count the Closed receipts and units per week (a receipt belongs to the week whose Monday is on or before it: a half-open range), and add the running units with `SUM() OVER`. Weeks without a receipt must still appear.

### RETAIL_SUPPLY_CHAIN-FULL-A13: Efficiency by producing warehouse

*Production*

For Completed runs, compare the actual material cost (used quantity × material cost) with `PlannedCost`. Per warehouse: runs, planned cost, actual cost and the overrun in percent (two decimals). Return the five largest overruns.

### RETAIL_SUPPLY_CHAIN-FULL-A14: Returns against dispatches

*Returns*

Per Bought product with returns: units dispatched (Closed), units returned (all statuses) and returned units as a percent of dispatched (one decimal, NULL when never dispatched). Aggregate each side first and return the ten highest.

### RETAIL_SUPPLY_CHAIN-FULL-A15: Stock turnover by warehouse

*Stock*

Turnover = Closed dispatch value / average stock value, where the average is (opening value + closing value) / 2 at unit cost. Per warehouse with dispatches: dispatch value, average stock value and turnover (three decimals). Return the five slowest and the five fastest with `UNION ALL`.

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

### RETAIL_SUPPLY_CHAIN-FULL-E02: A supplier scorecard

*Suppliers*

One row per outside supplier with a received PO: `SupplierName`, `LeadTimeDays`, `POs`, `Lines`,
`UnitsReceived`, `OnTimePct` (lines received on or before `ExpectedDate`, one decimal), `AvgDaysLate` (of late
lines, one decimal, NULL when none), `DefectPct` (inspections, two decimals), `AboveContract` (units × (paid −
contract)) and `ApprovedProducts`. Score = `OnTimePct` − 2 × `DefectPct` − `AboveContract` / 10; return the ten
lowest scores. Aggregate each source separately.

Acceptance checks: 10 rows; the first is SupplierName = Clearwater Retail Supply, LeadTimeDays = 7, POs = 1, Lines = 1, UnitsReceived = 77, OnTimePct = 0, AvgDaysLate = 3, DefectPct = 25, AboveContract = 32.34, ApprovedProducts = 4, Score = -53.23.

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

### RETAIL_SUPPLY_CHAIN-FULL-E05: Monthly inventory value bridge

*Inventory value*

Finance wants the stock value at standard cost month by month: start from the opening value (Σ
`OpeningQuantity` × `UnitCost`), then per month add the Closed receipts and returns, subtract the Closed dispatches,
and carry the closing value forward with `SUM() OVER`. Return per month `Receipts`, `Returns`, `Dispatches`, `Net`
and `ClosingValue`.

Acceptance checks: 11 rows; the first is Month = 2024-01-01, Receipts = 17500.08, Returns = 0, Dispatches = 0, Net = 17500.08, ClosingValue = 175476.38. The last closing value equals Σ `QuantityOnHand` × `UnitCost`.
