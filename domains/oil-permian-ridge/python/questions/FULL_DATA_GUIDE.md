# Full practice data — permian_full.py

[All topics](README.md)

The full Permian Ridge Energy source system: the same 18 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [permian_full.py](permian_full.py) next to your answer file and use `from permian_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**18 tables, 3,578 rows.**

## How the tables join

Each line is child.column -> parent.column (many children to one parent).

```text
SHIPMENTS.site_id -> SITES.site_id
SHIPMENTS.parent_shipment_id -> SHIPMENTS.shipment_id
SHIPMENTS.carrier_id -> CARRIERS.carrier_id
SHIPMENT_ITEMS.shipment_id -> SHIPMENTS.shipment_id
SHIPMENT_ITEMS.product_id -> PRODUCTS.product_id
SITE_DETAILS.site_id -> SITES.site_id
SHIPMENT_DELIVERIES.shipment_id -> SHIPMENTS.shipment_id
SHIPMENT_DELIVERIES.customer_id -> CUSTOMERS.customer_id
SHIPMENT_DELIVERIES.destination_site_id -> SITES.site_id
VEHICLES.carrier_id -> CARRIERS.carrier_id
DRIVERS.carrier_id -> CARRIERS.carrier_id
SHIPMENT_ASSIGNMENTS.shipment_id -> SHIPMENTS.shipment_id
SHIPMENT_ASSIGNMENTS.vehicle_id -> VEHICLES.vehicle_id
SHIPMENT_ASSIGNMENTS.driver_id -> DRIVERS.driver_id
PRODUCT_SPECS.product_id -> PRODUCTS.product_id
PRODUCT_PRICE_HISTORY.product_id -> PRODUCTS.product_id
SITE_INVENTORY.site_id -> SITES.site_id
SITE_INVENTORY.product_id -> PRODUCTS.product_id
INVOICES.shipment_id -> SHIPMENTS.shipment_id
INVOICES.customer_id -> CUSTOMERS.customer_id
INVOICE_PAYMENTS.invoice_id -> INVOICES.invoice_id
SAFETY_INCIDENTS.site_id -> SITES.site_id
SHIPMENT_STATUS_HISTORY.shipment_id -> SHIPMENTS.shipment_id
```

| Table | Rows | What one row is |
|---|---:|---|
| [SITES](#sites) | 50 | Origin sites dispatch many shipments. |
| [CARRIERS](#carriers) | 50 | Each shipment is assigned to one carrier. |
| [PRODUCTS](#products) | 50 | Product catalog; shipment lines retain historical unit prices. |
| [SHIPMENTS](#shipments) | 240 | The main business event. The optional parent ID links an event to a related earlier event. |
| [SHIPMENT_ITEMS](#shipment_items) | 492 | Bridge between shipments and oil products; one row per shipment/product combination. |
| [SITE_DETAILS](#site_details) | 50 | Location and capacity of each site (1:1 with sites). |
| [CUSTOMERS](#customers) | 80 | Industrial buyers of packaged lubricants. |
| [SHIPMENT_DELIVERIES](#shipment_deliveries) | 240 | Where each shipment goes. Terminal transfers (type C) go to another site; contract (A) and spot (B) deliveries go to a customer. Only Closed shipments are delivered. |
| [VEHICLES](#vehicles) | 150 | Carrier fleet: each carrier runs a box truck, a flatbed and a tractor-trailer. |
| [DRIVERS](#drivers) | 150 | Carrier drivers. |
| [SHIPMENT_ASSIGNMENTS](#shipment_assignments) | 240 | Vehicle and driver for each shipment, always from the shipment's carrier. The vehicle is the smallest one whose capacity covers the unit_count. |
| [PRODUCT_SPECS](#product_specs) | 50 | Product line, viscosity grade and pack size (1:1 with products). |
| [PRODUCT_PRICE_HISTORY](#product_price_history) | 200 | Quarterly list prices for 2024. The 2024-10-01 price equals the current products.price_per_unit. Shipment lines keep the price actually charged, which can differ from list. |
| [SITE_INVENTORY](#site_inventory) | 500 | Containers on hand per site and product on 2025-01-01. |
| [INVOICES](#invoices) | 154 | Customer invoices for delivered (Closed) customer shipments. invoice_amount = shipment_value; due_date = invoice_date + the customer payment terms. Status follows the payments received. |
| [INVOICE_PAYMENTS](#invoice_payments) | 170 | Cash received. Paid invoices: payments sum to invoice_amount. PartiallyPaid: less. Unpaid: none. |
| [SAFETY_INCIDENTS](#safety_incidents) | 40 | Health, safety and environment incidents at sites in 2024. |
| [SHIPMENT_STATUS_HISTORY](#shipment_status_history) | 672 | Workflow history of shipments: Pending → Open → Closed. The latest row per shipment matches its current status. Closed is the delivery time. |

## SITES

50 rows. Origin sites dispatch many shipments.

First 5 rows:

| site_id | site_name | site_code | region |
|---|---|---|---|
| 1 | Chicago Lubricants Terminal | TERM-0001 | North |
| 2 | Dallas Lubricants Terminal | TERM-0002 | South |
| 3 | Seattle Lubricants Terminal | TERM-0003 | West |
| 4 | Boston Lubricants Terminal | TERM-0004 | East |
| 5 | Atlanta Lubricants Terminal | TERM-0005 | South |

## CARRIERS

50 rows. Each shipment is assigned to one carrier.

First 5 rows:

| carrier_id | carrier_name | carrier_code | active |
|---|---|---|---|
| 1 | Cedar Grove Bulk Transport | OC-0001 | True |
| 2 | Northstar Bulk Transport | OC-0002 | True |
| 3 | Riverbend Bulk Transport | OC-0003 | True |
| 4 | Summit Ridge Bulk Transport | OC-0004 | True |
| 5 | Oak Harbor Bulk Transport | OC-0005 | True |

## PRODUCTS

50 rows. Product catalog; shipment lines retain historical unit prices.

First 5 rows:

| product_id | product_name | product_code | price_per_unit |
|---|---|---|---|
| 1 | Hydraulic Oil ISO 32 - 1L | LUBE-00001 | 3.4 |
| 2 | Hydraulic Oil ISO 32 - 5L | LUBE-00002 | 17.0 |
| 3 | Hydraulic Oil ISO 32 - 20L | LUBE-00003 | 68.0 |
| 4 | Hydraulic Oil ISO 32 - 60L | LUBE-00004 | 204.0 |
| 5 | Hydraulic Oil ISO 32 - 205L | LUBE-00005 | 697.0 |

## SHIPMENTS

240 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| shipment_id | site_id | shipment_reference | shipment_type | status | shipment_value | unit_count | ship_date | dispatched_at | recorded_at | note | backup_note | parent_shipment_id | carrier_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 10 | OIL-20240101-00001 | A | Closed | 10440.0 | 30 | 2024-01-01 | 2024-01-01T12:20:55 | 2024-01-01T12:21:01+00:00 | Packaged lubricant consignment; sealed containers | None | None | 32 |
| 2 | 24 | OIL-20240102-00002 | A | Closed | 10178.2 | 83 | 2024-01-02 | 2024-01-02T13:32:43 | 2024-01-02T13:34:00+00:00 | Packaged lubricant consignment; sealed containers | None | None | 17 |
| 3 | 14 | OIL-20240104-00003 | C | Closed | 633.0 | 11 | 2024-01-04 | 2024-01-04T16:17:31 | 2024-01-04T16:17:41+00:00 | Packaged lubricant consignment; sealed containers | None | None | 12 |
| 4 | 6 | OIL-20240105-00004 | A | Closed | 25425.54 | 61 | 2024-01-05 | 2024-01-05T08:56:59 | 2024-01-05T08:58:05+00:00 | Packaged lubricant consignment; sealed containers | None | None | 35 |
| 5 | 23 | OIL-20240107-00005 | A | Closed | 12287.33 | 53 | 2024-01-07 | 2024-01-07T17:52:04 | 2024-01-07T17:53:16+00:00 | Packaged lubricant consignment; sealed containers | None | None | 33 |

## SHIPMENT_ITEMS

492 rows. Bridge between shipments and oil products; one row per shipment/product combination.

First 5 rows:

| shipment_item_id | shipment_id | product_id | quantity | price_per_unit |
|---|---|---|---|---|
| 1 | 1 | 34 | 30 | 348.0 |
| 2 | 2 | 31 | 37 | 5.8 |
| 3 | 2 | 14 | 46 | 216.6 |
| 4 | 3 | 18 | 5 | 106.08 |
| 5 | 3 | 7 | 6 | 17.1 |

## SITE_DETAILS

50 rows. Location and capacity of each site (1:1 with sites).

First 5 rows:

| site_id | city | state | site_type | storage_capacity_containers | opened_date |
|---|---|---|---|---|---|
| 1 | Chicago | IL | Terminal | 5187 | 2011-03-29 |
| 2 | Dallas | TX | Terminal | 10843 | 2007-12-10 |
| 3 | Seattle | WA | Terminal | 8130 | 2012-09-30 |
| 4 | Boston | MA | Terminal | 4951 | 1998-04-10 |
| 5 | Atlanta | GA | Terminal | 10430 | 2000-12-07 |

## CUSTOMERS

80 rows. Industrial buyers of packaged lubricants.

First 5 rows:

| customer_id | customer_name | industry | city | state | credit_limit | payment_terms_days |
|---|---|---|---|---|---|---|
| 1 | Willow Brook Fleet Services Columbus | Transportation | Columbus | OH | 500000.0 | 60 |
| 2 | Stonebridge Construction Sacramento | Construction | Sacramento | CA | 100000.0 | 45 |
| 3 | Elm Grove Farm Co-op Austin | Agriculture | Austin | TX | 100000.0 | 30 |
| 4 | Summit Ridge Mining Tulsa | Mining | Tulsa | OK | 50000.0 | 45 |
| 5 | Silver Birch Machine Works Denver | Manufacturing | Denver | CO | 100000.0 | 45 |

## SHIPMENT_DELIVERIES

240 rows. Where each shipment goes. Terminal transfers (type C) go to another site; contract (A) and spot (B) deliveries go to a customer. Only Closed shipments are delivered.

First 5 rows:

| delivery_id | shipment_id | customer_id | destination_site_id | delivered_at | received_by | delivery_condition |
|---|---|---|---|---|---|---|
| 1 | 1 | 11 | None | 2024-01-05T00:20:55 | Olivia Brooks | Good |
| 2 | 2 | 4 | None | 2024-01-05T18:32:43 | Samuel Foster | Good |
| 3 | 3 | None | 35 | 2024-01-08T07:17:31 | Grace Parker | Good |
| 4 | 4 | 48 | None | 2024-01-06T12:56:59 | Amelia Robinson | Good |
| 5 | 5 | 29 | None | 2024-01-08T13:52:04 | Isabella Hughes | Good |

## VEHICLES

150 rows. Carrier fleet: each carrier runs a box truck, a flatbed and a tractor-trailer.

First 5 rows:

| vehicle_id | carrier_id | plate_number | vehicle_type | capacity_containers | model_year |
|---|---|---|---|---|---|
| 1 | 1 | MD-1880-HG | Box Truck | 60 | 2020 |
| 2 | 1 | VA-6140-SW | Flatbed | 120 | 2014 |
| 3 | 1 | TX-2547-LD | Tractor-Trailer | 400 | 2019 |
| 4 | 2 | NC-4612-KH | Box Truck | 60 | 2019 |
| 5 | 2 | MI-5033-BL | Flatbed | 120 | 2015 |

## DRIVERS

150 rows. Carrier drivers.

First 5 rows:

| driver_id | carrier_id | first_name | last_name | license_class | hazmat_endorsed | hire_date |
|---|---|---|---|---|---|---|
| 1 | 1 | Liam | Clark | CDL-B | True | 2012-05-25 |
| 2 | 1 | Henry | Brooks | CDL-A | False | 2022-09-28 |
| 3 | 1 | Elijah | Shah | CDL-A | True | 2023-11-21 |
| 4 | 2 | Leo | Kim | CDL-B | False | 2017-08-10 |
| 5 | 2 | Isabella | Wilson | CDL-A | True | 2012-04-05 |

## SHIPMENT_ASSIGNMENTS

240 rows. Vehicle and driver for each shipment, always from the shipment's carrier. The vehicle is the smallest one whose capacity covers the unit_count.

First 5 rows:

| assignment_id | shipment_id | vehicle_id | driver_id |
|---|---|---|---|
| 1 | 1 | 94 | 94 |
| 2 | 2 | 50 | 50 |
| 3 | 3 | 34 | 35 |
| 4 | 4 | 104 | 105 |
| 5 | 5 | 97 | 99 |

## PRODUCT_SPECS

50 rows. Product line, viscosity grade and pack size (1:1 with products).

First 5 rows:

| product_id | product_line | grade | pack_size_litres | hazmat_class |
|---|---|---|---|---|
| 1 | Hydraulic Oil | ISO 32 | 1.0 | Not regulated |
| 2 | Hydraulic Oil | ISO 32 | 5.0 | Not regulated |
| 3 | Hydraulic Oil | ISO 32 | 20.0 | Not regulated |
| 4 | Hydraulic Oil | ISO 32 | 60.0 | Not regulated |
| 5 | Hydraulic Oil | ISO 32 | 205.0 | Not regulated |

## PRODUCT_PRICE_HISTORY

200 rows. Quarterly list prices for 2024. The 2024-10-01 price equals the current products.price_per_unit. Shipment lines keep the price actually charged, which can differ from list.

First 5 rows:

| price_id | product_id | effective_date | list_price_per_unit |
|---|---|---|---|
| 1 | 1 | 2024-01-01 | 3.48 |
| 2 | 1 | 2024-04-01 | 3.37 |
| 3 | 1 | 2024-07-01 | 3.13 |
| 4 | 1 | 2024-10-01 | 3.4 |
| 5 | 2 | 2024-01-01 | 15.87 |

## SITE_INVENTORY

500 rows. Containers on hand per site and product on 2025-01-01.

First 5 rows:

| site_inventory_id | site_id | product_id | quantity_containers | snapshot_date |
|---|---|---|---|---|
| 1 | 1 | 26 | 438 | 2025-01-01 |
| 2 | 1 | 20 | 71 | 2025-01-01 |
| 3 | 1 | 5 | 674 | 2025-01-01 |
| 4 | 1 | 15 | 851 | 2025-01-01 |
| 5 | 1 | 48 | 536 | 2025-01-01 |

## INVOICES

154 rows. Customer invoices for delivered (Closed) customer shipments. invoice_amount = shipment_value; due_date = invoice_date + the customer payment terms. Status follows the payments received.

First 5 rows:

| invoice_id | shipment_id | customer_id | invoice_number | invoice_date | due_date | invoice_amount | invoice_status |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 11 | INV-2024-00001 | 2024-01-05 | 2024-02-04 | 10440.0 | Paid |
| 2 | 2 | 4 | INV-2024-00002 | 2024-01-05 | 2024-02-19 | 10178.2 | PartiallyPaid |
| 3 | 4 | 48 | INV-2024-00003 | 2024-01-06 | 2024-02-20 | 25425.54 | Paid |
| 4 | 5 | 29 | INV-2024-00004 | 2024-01-08 | 2024-02-22 | 12287.33 | Paid |
| 5 | 7 | 80 | INV-2024-00005 | 2024-01-14 | 2024-02-13 | 9987.35 | Paid |

## INVOICE_PAYMENTS

170 rows. Cash received. Paid invoices: payments sum to invoice_amount. PartiallyPaid: less. Unpaid: none.

First 5 rows:

| payment_id | invoice_id | payment_date | amount | payment_method |
|---|---|---|---|---|
| 1 | 1 | 2024-02-01 | 10440.0 | Wire |
| 2 | 2 | 2024-02-10 | 5469.95 | Check |
| 3 | 3 | 2024-02-28 | 25425.54 | ACH |
| 4 | 4 | 2024-03-09 | 12287.33 | Check |
| 5 | 5 | 2024-02-12 | 4993.68 | Check |

## SAFETY_INCIDENTS

40 rows. Health, safety and environment incidents at sites in 2024.

First 5 rows:

| incident_id | site_id | incident_date | category | severity | lost_work_days | description |
|---|---|---|---|---|---|---|
| 1 | 20 | 2024-06-02 | Vehicle | Medium | 3 | Forklift contact with racking |
| 2 | 14 | 2024-12-31 | Vehicle | Low | 0 | Forklift contact with racking |
| 3 | 46 | 2024-05-04 | Equipment | Low | 0 | Pump seal failure |
| 4 | 12 | 2024-04-20 | Vehicle | Low | 0 | Forklift contact with racking |
| 5 | 6 | 2024-10-13 | Near Miss | Low | 0 | Unsecured pallet spotted |

## SHIPMENT_STATUS_HISTORY

672 rows. Workflow history of shipments: Pending → Open → Closed. The latest row per shipment matches its current status. Closed is the delivery time.

First 5 rows:

| status_history_id | shipment_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T12:20:55 |
| 2 | 1 | Pending | Open | 2024-01-02T21:02:50 |
| 3 | 1 | Open | Closed | 2024-01-05T00:20:55 |
| 4 | 2 | None | Pending | 2024-01-02T13:32:43 |
| 5 | 2 | Pending | Open | 2024-01-04T20:08:27 |
