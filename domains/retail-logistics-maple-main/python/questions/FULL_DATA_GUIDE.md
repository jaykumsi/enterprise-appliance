# Full practice data — maplemain_distribution_full.py

[All topics](README.md)

The full Maple & Main Distribution source system: the same 16 tables and rows as the SQL Server scripts and the lakehouse files, as Python lists of dicts. Copy [maplemain_distribution_full.py](maplemain_distribution_full.py) next to your answer file and use `from maplemain_distribution_full import *`. Columns are snake_case; money is float, flags are bool, dates and timestamps are ISO strings (`datetime.fromisoformat` reads them) and missing values are `None`.

**16 tables, 4,226 rows.**

## How the tables join

Each line is child.column -> parent.column (many children to one parent).

```text
SHIPMENTS.customer_id -> CUSTOMERS.customer_id
SHIPMENTS.parent_shipment_id -> SHIPMENTS.shipment_id
SHIPMENTS.carrier_id -> CARRIERS.carrier_id
SHIPMENT_PACKAGES.shipment_id -> SHIPMENTS.shipment_id
TRACKING_EVENTS.package_id -> SHIPMENT_PACKAGES.package_id
CUSTOMER_ADDRESSES.customer_id -> CUSTOMERS.customer_id
SHIPMENT_DESTINATIONS.shipment_id -> SHIPMENTS.shipment_id
SHIPMENT_DESTINATIONS.origin_hub_id -> HUBS.hub_id
SHIPMENT_DESTINATIONS.delivery_address_id -> CUSTOMER_ADDRESSES.address_id
VEHICLES.carrier_id -> CARRIERS.carrier_id
DRIVERS.carrier_id -> CARRIERS.carrier_id
DELIVERY_ATTEMPTS.package_id -> SHIPMENT_PACKAGES.package_id
DELIVERY_ATTEMPTS.driver_id -> DRIVERS.driver_id
CARRIER_RATES.carrier_id -> CARRIERS.carrier_id
CARRIER_INVOICES.carrier_id -> CARRIERS.carrier_id
PACKAGE_CLAIMS.package_id -> SHIPMENT_PACKAGES.package_id
DELIVERY_RATINGS.shipment_id -> SHIPMENTS.shipment_id
SHIPMENT_STATUS_HISTORY.shipment_id -> SHIPMENTS.shipment_id
```

| Table | Rows | What one row is |
|---|---:|---|
| [CUSTOMERS](#customers) | 100 | Customers request retail deliveries; one customer may have many shipments. |
| [CARRIERS](#carriers) | 50 | Delivery partners; each shipment is assigned to one carrier. |
| [SHIPMENTS](#shipments) | 240 | The main business event. The optional parent ID links an event to a related earlier event. |
| [SHIPMENT_PACKAGES](#shipment_packages) | 427 | Physical parcels with individual tracking numbers and promised delivery dates. |
| [TRACKING_EVENTS](#tracking_events) | 1194 | Append-only package scan history; select the latest scan rather than counting it as another package. |
| [HUBS](#hubs) | 50 | Pickup stations and sorting hubs. hub_name matches tracking_events.location_name (except "Recipient address"), so scans join to hubs by name. |
| [CUSTOMER_ADDRESSES](#customer_addresses) | 128 | Postal addresses. Each customer has exactly one primary address (Delivery); about 30% also have a Billing address. |
| [SHIPMENT_DESTINATIONS](#shipment_destinations) | 240 | Route of each shipment (1:1): origin = the pickup station of its first scan; destination = the customer's Delivery address. |
| [VEHICLES](#vehicles) | 150 | Carrier vehicles: a van, a box truck and a tractor-trailer per carrier. |
| [DRIVERS](#drivers) | 150 | Carrier drivers. |
| [DELIVERY_ATTEMPTS](#delivery_attempts) | 403 | Doorstep attempts for delivered packages, by a driver of the shipment's carrier. The Delivered attempt time equals the first Delivered scan; about 12% had a failed attempt the day before. |
| [CARRIER_RATES](#carrier_rates) | 150 | Carrier rate card for 2024 by weight band (from inclusive, to exclusive). Rated cost of a package = base_charge + per_kg_charge × weight_kg. |
| [CARRIER_INVOICES](#carrier_invoices) | 173 | Monthly carrier bills. shipment_count and invoice_amount = count and sum of freight_charge of the carrier's Closed shipments by ship_date month. |
| [PACKAGE_CLAIMS](#package_claims) | 30 | Customer claims. Lost claims are only on packages with no Delivered scan; Late claims only on packages delivered after promised_date. |
| [DELIVERY_RATINGS](#delivery_ratings) | 69 | Customer ratings left after delivery (about a third of delivered shipments). |
| [SHIPMENT_STATUS_HISTORY](#shipment_status_history) | 672 | Workflow history of shipments: Pending → Open → Closed. The latest row per shipment matches its current status. Open starts at the first InTransit scan; Closed at the last Delivered scan. |

## CUSTOMERS

100 rows. Customers request retail deliveries; one customer may have many shipments.

First 5 rows:

| customer_id | customer_name | customer_code | region |
|---|---|---|---|
| 1 | Olivia Bennett | LC-000001 | North |
| 2 | Liam Shah | LC-000002 | South |
| 3 | Emma Hughes | LC-000003 | West |
| 4 | Noah Turner | LC-000004 | East |
| 5 | Amelia Kim | LC-000005 | South |

## CARRIERS

50 rows. Delivery partners; each shipment is assigned to one carrier.

First 5 rows:

| carrier_id | carrier_name | carrier_code | service_level |
|---|---|---|---|
| 1 | Cedar Grove Parcel Services | CR-0001 | Ground |
| 2 | Northstar Parcel Services | CR-0002 | Ground |
| 3 | Riverbend Parcel Services | CR-0003 | Ground |
| 4 | Summit Ridge Parcel Services | CR-0004 | Ground |
| 5 | Oak Harbor Parcel Services | CR-0005 | Ground |

## SHIPMENTS

240 rows. The main business event. The optional parent ID links an event to a related earlier event.

First 5 rows:

| shipment_id | customer_id | shipment_reference | shipment_category | status | freight_charge | declared_packages | ship_date | dispatched_at | recorded_at | note | backup_note | parent_shipment_id | carrier_id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 78 | RET-20240101-00001 | C | Closed | 93.99 | 1 | 2024-01-01 | 2024-01-01T14:56:28 | 2024-01-01T14:56:32+00:00 | Customer delivery; standard packaging | None | None | 38 |
| 2 | 39 | RET-20240102-00002 | A | Closed | 50.83 | 3 | 2024-01-02 | 2024-01-02T15:56:38 | 2024-01-02T15:57:38+00:00 | Customer delivery; standard packaging | None | None | 18 |
| 3 | 55 | RET-20240104-00003 | C | Closed | 202.33 | 2 | 2024-01-04 | 2024-01-04T11:22:47 | 2024-01-04T11:24:14+00:00 | Customer delivery; standard packaging | None | None | 42 |
| 4 | 51 | RET-20240105-00004 | C | Closed | 214.38 | 3 | 2024-01-05 | 2024-01-05T14:02:36 | 2024-01-05T14:04:02+00:00 | Customer delivery; standard packaging | None | None | 36 |
| 5 | 90 | RET-20240107-00005 | B | Closed | 22.35 | 1 | 2024-01-07 | 2024-01-07T12:24:47 | 2024-01-07T12:25:40+00:00 | Customer delivery; standard packaging | None | None | 21 |

## SHIPMENT_PACKAGES

427 rows. Physical parcels with individual tracking numbers and promised delivery dates.

First 5 rows:

| package_id | shipment_id | tracking_number | weight_kg | promised_date |
|---|---|---|---|---|
| 1 | 1 | TRK24000000000001 | 42.6 | 2024-01-05 |
| 2 | 2 | TRK24000000000002 | 5.11 | 2024-01-06 |
| 3 | 2 | TRK24000000000003 | 11.44 | 2024-01-06 |
| 4 | 2 | TRK24000000000004 | 6.78 | 2024-01-06 |
| 5 | 3 | TRK24000000000005 | 51.22 | 2024-01-08 |

## TRACKING_EVENTS

1194 rows. Append-only package scan history; select the latest scan rather than counting it as another package.

First 5 rows:

| tracking_event_id | package_id | scan_reference | event_status | scan_time | location_name |
|---|---|---|---|---|---|
| 1 | 1 | SCN-0000000001 | PickedUp | 2024-01-01T15:56:28 | Nashville pickup station |
| 2 | 1 | SCN-0000000002 | InTransit | 2024-01-01T22:56:28 | Nashville sorting hub |
| 3 | 1 | SCN-0000000003 | Delivered | 2024-01-04T14:56:28 | Recipient address |
| 4 | 2 | SCN-0000000004 | PickedUp | 2024-01-02T16:56:38 | Boise pickup station |
| 5 | 2 | SCN-0000000005 | InTransit | 2024-01-02T23:56:38 | Boise sorting hub |

## HUBS

50 rows. Pickup stations and sorting hubs. hub_name matches tracking_events.location_name (except "Recipient address"), so scans join to hubs by name.

First 5 rows:

| hub_id | hub_name | hub_code | city | state | region | hub_type |
|---|---|---|---|---|---|---|
| 1 | Chicago pickup station | PU-001 | Chicago | IL | North | Pickup |
| 2 | Chicago sorting hub | SH-001 | Chicago | IL | North | Sort |
| 3 | Dallas pickup station | PU-002 | Dallas | TX | South | Pickup |
| 4 | Dallas sorting hub | SH-002 | Dallas | TX | South | Sort |
| 5 | Seattle pickup station | PU-003 | Seattle | WA | West | Pickup |

## CUSTOMER_ADDRESSES

128 rows. Postal addresses. Each customer has exactly one primary address (Delivery); about 30% also have a Billing address.

First 5 rows:

| address_id | customer_id | address_type | line1 | line2 | city | state | postal_code | country_code | is_primary |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | Delivery | 2852 Sunset Ln | None | Columbus | OH | 43296 | US | True |
| 2 | 2 | Delivery | 251 Lincoln Dr | None | Austin | TX | 78768 | US | True |
| 3 | 3 | Delivery | 6880 Park Ln | Apt 15 | Seattle | WA | 98188 | US | True |
| 4 | 4 | Delivery | 3083 Jefferson St | None | Richmond | VA | 23288 | US | True |
| 5 | 5 | Delivery | 1985 Church Way | Apt 15 | Charlotte | NC | 28261 | US | True |

## SHIPMENT_DESTINATIONS

240 rows. Route of each shipment (1:1): origin = the pickup station of its first scan; destination = the customer's Delivery address.

First 5 rows:

| shipment_id | origin_hub_id | delivery_address_id |
|---|---|---|
| 1 | 25 | 96 |
| 2 | 35 | 46 |
| 3 | 33 | 67 |
| 4 | 21 | 62 |
| 5 | 41 | 114 |

## VEHICLES

150 rows. Carrier vehicles: a van, a box truck and a tractor-trailer per carrier.

First 5 rows:

| vehicle_id | carrier_id | fleet_number | vehicle_type | capacity_kg |
|---|---|---|---|---|
| 1 | 1 | LG-00001 | Van | 900.0 |
| 2 | 1 | LG-00002 | Box Truck | 4000.0 |
| 3 | 1 | LG-00003 | Tractor-Trailer | 18000.0 |
| 4 | 2 | LG-00004 | Van | 900.0 |
| 5 | 2 | LG-00005 | Box Truck | 4000.0 |

## DRIVERS

150 rows. Carrier drivers.

First 5 rows:

| driver_id | carrier_id | first_name | last_name | hire_date |
|---|---|---|---|---|
| 1 | 1 | Amelia | Patel | 2019-09-11 |
| 2 | 1 | Mia | Patel | 2018-04-13 |
| 3 | 1 | Samuel | Wilson | 2012-09-02 |
| 4 | 2 | Ella | Martinez | 2017-06-14 |
| 5 | 2 | Harper | Foster | 2016-07-17 |

## DELIVERY_ATTEMPTS

403 rows. Doorstep attempts for delivered packages, by a driver of the shipment's carrier. The Delivered attempt time equals the first Delivered scan; about 12% had a failed attempt the day before.

First 5 rows:

| attempt_id | package_id | driver_id | attempt_at | attempt_outcome |
|---|---|---|---|---|
| 1 | 4 | 53 | 2024-01-03T15:56:38 | NoAccess |
| 2 | 1 | 113 | 2024-01-04T14:56:28 | Delivered |
| 3 | 2 | 53 | 2024-01-04T15:56:38 | CustomerAbsent |
| 4 | 4 | 52 | 2024-01-04T15:56:38 | Delivered |
| 5 | 2 | 53 | 2024-01-05T15:56:38 | Delivered |

## CARRIER_RATES

150 rows. Carrier rate card for 2024 by weight band (from inclusive, to exclusive). Rated cost of a package = base_charge + per_kg_charge × weight_kg.

First 5 rows:

| rate_id | carrier_id | weight_from_kg | weight_to_kg | base_charge | per_kg_charge | effective_date |
|---|---|---|---|---|---|---|
| 1 | 1 | 0.0 | 10.0 | 6.5 | 0.9 | 2024-01-01 |
| 2 | 1 | 10.0 | 30.0 | 9.0 | 0.75 | 2024-01-01 |
| 3 | 1 | 30.0 | 1000.0 | 14.0 | 0.6 | 2024-01-01 |
| 4 | 2 | 0.0 | 10.0 | 6.5 | 0.9 | 2024-01-01 |
| 5 | 2 | 10.0 | 30.0 | 9.0 | 0.75 | 2024-01-01 |

## CARRIER_INVOICES

173 rows. Monthly carrier bills. shipment_count and invoice_amount = count and sum of freight_charge of the carrier's Closed shipments by ship_date month.

First 5 rows:

| carrier_invoice_id | carrier_id | invoice_month | invoice_number | shipment_count | invoice_amount |
|---|---|---|---|---|---|
| 1 | 1 | 2024-02-01 | CI-001-202402 | 1 | 38.46 |
| 2 | 1 | 2024-05-01 | CI-001-202405 | 1 | 22.01 |
| 3 | 1 | 2024-07-01 | CI-001-202407 | 1 | 15.79 |
| 4 | 1 | 2024-10-01 | CI-001-202410 | 1 | 16.21 |
| 5 | 2 | 2024-10-01 | CI-002-202410 | 1 | 50.68 |

## PACKAGE_CLAIMS

30 rows. Customer claims. Lost claims are only on packages with no Delivered scan; Late claims only on packages delivered after promised_date.

First 5 rows:

| claim_id | package_id | claim_date | claim_type | claim_amount | claim_status |
|---|---|---|---|---|---|
| 1 | 87 | 2024-03-20 | Damaged | 29.46 | Approved |
| 2 | 107 | 2024-04-01 | Damaged | 669.49 | Approved |
| 3 | 343 | 2024-10-31 | Late | 17.99 | Approved |
| 4 | 199 | 2024-06-23 | Damaged | 9.21 | Rejected |
| 5 | 180 | 2024-06-12 | Damaged | 2.34 | Open |

## DELIVERY_RATINGS

69 rows. Customer ratings left after delivery (about a third of delivered shipments).

First 5 rows:

| rating_id | shipment_id | rating | rating_comment | rated_at |
|---|---|---|---|---|
| 1 | 2 | 5 | Arrived early, great service | 2024-01-07T21:56:38 |
| 2 | 8 | 5 | Arrived early, great service | 2024-01-17T19:51:38 |
| 3 | 11 | 5 | Arrived early, great service | 2024-01-22T16:59:34 |
| 4 | 20 | 3 | Fine | 2024-02-04T12:32:49 |
| 5 | 22 | 5 | Arrived early, great service | 2024-02-05T19:54:55 |

## SHIPMENT_STATUS_HISTORY

672 rows. Workflow history of shipments: Pending → Open → Closed. The latest row per shipment matches its current status. Open starts at the first InTransit scan; Closed at the last Delivered scan.

First 5 rows:

| status_history_id | shipment_id | from_status | to_status | changed_at |
|---|---|---|---|---|
| 1 | 1 | None | Pending | 2024-01-01T14:56:28 |
| 2 | 1 | Pending | Open | 2024-01-01T22:56:28 |
| 3 | 1 | Open | Closed | 2024-01-04T14:56:28 |
| 4 | 2 | None | Pending | 2024-01-02T15:56:38 |
| 5 | 2 | Pending | Open | 2024-01-02T23:56:38 |
