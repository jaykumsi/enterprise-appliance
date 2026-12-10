"""Check the business rules stated in each domains/<slug>/README.md against the generated data.

    python domains/full_model/test_domains.py

Needs duckdb (pip install duckdb). Each query returns the rows that BREAK a rule,
so every query must return zero rows. Reads the Parquet copies.
"""
import pathlib
import sys

import duckdb

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'SQL' / 'Excerises'))
from company_paths import FOLDERS  # noqa: E402  (slug -> company folder)

RULES = {
    'retail': {
        'loyalty points = whole dollars of Closed orders': """
            SELECT l.customer_id FROM loyalty_members l
            JOIN (SELECT customer_id, floor(sum(order_total)) pts FROM orders WHERE order_status='Closed' GROUP BY 1) o USING (customer_id)
            WHERE l.points_balance <> o.pts""",
        'refund = qty x line price, qty <= line qty': """
            SELECT r.return_id FROM returns r JOIN order_items i USING (order_item_id)
            WHERE r.return_quantity > i.quantity OR abs(r.refund_amount - r.return_quantity*i.unit_price) > 0.005""",
        'review matches its order line': """
            SELECT v.review_id FROM product_reviews v JOIN order_items i USING (order_item_id) JOIN orders o USING (order_id)
            WHERE v.product_id <> i.product_id OR v.customer_id <> o.customer_id""",
        'promotion date window': """
            SELECT op.order_id FROM order_promotions op JOIN orders o USING (order_id) JOIN promotions p USING (promotion_id)
            WHERE CAST(o.order_date AS DATE) NOT BETWEEN CAST(p.start_date AS DATE) AND CAST(p.end_date AS DATE)""",
        'store orders fulfilled in store, no Pending fulfilment': """
            SELECT f.order_id FROM order_fulfillments f JOIN orders o USING (order_id)
            WHERE o.order_status='Pending' OR (o.sales_channel='B') <> (f.fulfillment_type='InStore')""",
    },
    'banking': {
        'current = opening + Closed credits - debits - fees': """
            SELECT p.account_id FROM account_profiles p LEFT JOIN (
              SELECT account_id, sum(CASE transaction_type WHEN 'A' THEN amount ELSE -amount END) net
              FROM transactions WHERE status='Closed' GROUP BY 1) t USING (account_id)
            WHERE abs(p.current_balance - p.opening_balance - coalesce(t.net,0)) > 0.01""",
        'ownership per account sums to 100': """
            SELECT account_id FROM account_holders GROUP BY 1 HAVING sum(ownership_percent) <> 100""",
        'primary holder = account owner': """
            SELECT h.account_id FROM account_holders h JOIN accounts a USING (account_id)
            WHERE h.holder_role='Primary' AND h.customer_id <> a.customer_id""",
        'card holder holds the account': """
            SELECT c.card_id FROM cards c LEFT JOIN account_holders h USING (account_id, customer_id) WHERE h.account_id IS NULL""",
        'loan product by principal': """
            SELECT l.loan_id FROM loans l JOIN loan_terms t USING (loan_id)
            WHERE t.product_id <> CASE WHEN l.principal < 30000 THEN 5 WHEN l.principal < 90000 THEN 6 ELSE 7 END""",
        'collateral only on secured loans': """
            SELECT c.loan_id FROM loan_collateral c JOIN loan_terms t USING (loan_id) WHERE t.product_id NOT IN (6,7)""",
        'card transactions only on Active cards': """
            SELECT x.card_id FROM card_transactions x JOIN cards c USING (card_id) WHERE c.card_status <> 'Active'""",
    },
    'pharma': {
        'only released batches hold inventory': """
            SELECT i.batch_id FROM inventory i LEFT JOIN batch_releases r USING (batch_id) WHERE r.batch_id IS NULL""",
        'Closed batches passed four tests': """
            SELECT b.batch_id FROM batches b LEFT JOIN quality_tests q USING (batch_id) WHERE b.status='Closed'
            GROUP BY 1 HAVING count(q.batch_id) <> 4 OR count_if(q.test_result='Fail') > 0""",
        'release after last test': """
            SELECT r.batch_id FROM batch_releases r JOIN quality_tests q USING (batch_id)
            GROUP BY 1, r.release_date HAVING CAST(r.release_date AS DATE) < max(CAST(q.tested_at AS TIMESTAMP))::DATE""",
        'sales never exceed counted stock': """
            SELECT l.batch_id, o.warehouse_id FROM sales_order_lines l JOIN sales_orders o USING (sales_order_id)
            JOIN inventory i ON i.batch_id=l.batch_id AND i.warehouse_id=o.warehouse_id
            WHERE o.order_status <> 'Cancelled' GROUP BY 1, 2, i.quantity_on_hand HAVING sum(l.quantity_packs) > i.quantity_on_hand""",
        'sold batch is stocked at the order warehouse': """
            SELECT l.sales_order_line_id FROM sales_order_lines l JOIN sales_orders o USING (sales_order_id)
            LEFT JOIN inventory i ON i.batch_id=l.batch_id AND i.warehouse_id=o.warehouse_id WHERE i.batch_id IS NULL""",
        'recalled batches never sold': """
            SELECT l.batch_id FROM sales_order_lines l JOIN recalls r USING (batch_id)""",
        'excursion flag matches temperature': """
            SELECT temperature_log_id FROM temperature_logs WHERE is_excursion <> (temperature_c < 15 OR temperature_c > 25)""",
    },
    'healthcare': {
        'one Completed appointment per encounter': """
            SELECT e.encounter_id FROM encounters e LEFT JOIN appointments a ON a.encounter_id=e.encounter_id
            GROUP BY 1 HAVING count(a.encounter_id) <> 1""",
        'appointment clinic is one of the doctor clinics': """
            SELECT a.appointment_id FROM appointments a LEFT JOIN doctor_clinic_assignments d USING (doctor_id, clinic_id)
            WHERE d.doctor_id IS NULL""",
        'appointment patient/doctor match the encounter': """
            SELECT a.appointment_id FROM appointments a JOIN encounters e USING (encounter_id)
            WHERE a.patient_id <> e.patient_id OR a.doctor_id <> e.doctor_id""",
        'claim coverage belongs to patient and is active': """
            SELECT c.claim_id FROM claims c JOIN encounters e USING (encounter_id) JOIN patient_coverages v USING (coverage_id)
            WHERE v.patient_id <> e.patient_id OR CAST(e.encounter_date AS DATE) < CAST(v.start_date AS DATE)
               OR CAST(e.encounter_date AS DATE) > coalesce(CAST(v.end_date AS DATE), DATE '9999-12-31')""",
        'claims only for Closed encounters, billed = charge': """
            SELECT c.claim_id FROM claims c JOIN encounters e USING (encounter_id)
            WHERE e.status <> 'Closed' OR abs(c.billed_amount - e.charge) > 0.005""",
        'paid claims: allowed = paid + patient share': """
            SELECT claim_id FROM claims WHERE claim_status='Paid'
              AND abs(allowed_amount - paid_amount - patient_responsibility) > 0.005""",
        'no vitals for telehealth': """
            SELECT v.vital_id FROM vitals v JOIN encounters e USING (encounter_id) WHERE e.encounter_type='C'""",
    },
    'oil': {
        'invoice amount = shipment value': """
            SELECT i.invoice_id FROM invoices i JOIN shipments s USING (shipment_id) WHERE abs(i.invoice_amount - s.shipment_value) > 0.005""",
        'invoice status follows payments': """
            SELECT i.invoice_id FROM invoices i LEFT JOIN (SELECT invoice_id, sum(amount) paid FROM invoice_payments GROUP BY 1) p USING (invoice_id)
            WHERE (i.invoice_status='Paid' AND abs(coalesce(p.paid,0) - i.invoice_amount) > 0.01)
               OR (i.invoice_status='PartiallyPaid' AND NOT (coalesce(p.paid,0) > 0 AND p.paid < i.invoice_amount))
               OR (i.invoice_status='Unpaid' AND p.paid IS NOT NULL)""",
        'vehicle and driver from the shipment carrier, capacity covers units': """
            SELECT a.shipment_id FROM shipment_assignments a JOIN shipments s USING (shipment_id)
            JOIN vehicles v USING (vehicle_id) JOIN drivers d USING (driver_id)
            WHERE v.carrier_id <> s.carrier_id OR d.carrier_id <> s.carrier_id OR v.capacity_containers < s.unit_count""",
        'terminal transfers go to a site, others to a customer': """
            SELECT d.shipment_id FROM shipment_deliveries d JOIN shipments s USING (shipment_id)
            WHERE (s.shipment_type='C') <> (d.destination_site_id IS NOT NULL) OR d.destination_site_id = s.site_id""",
        'only Closed shipments delivered': """
            SELECT d.shipment_id FROM shipment_deliveries d JOIN shipments s USING (shipment_id)
            WHERE (s.status='Closed') <> (d.delivered_at IS NOT NULL)""",
        'October list price = current price': """
            SELECT h.product_id FROM product_price_history h JOIN products p USING (product_id)
            WHERE CAST(h.effective_date AS DATE)=DATE '2024-10-01' AND h.list_price_per_unit <> p.price_per_unit""",
    },
    'retail_supply_chain': {
        'PO receipt matches its movement': """
            SELECT l.po_line_id FROM purchase_order_lines l JOIN purchase_orders o USING (purchase_order_id)
            JOIN stock_movements m ON m.movement_id=l.receipt_movement_id
            WHERE m.product_id <> l.product_id OR m.warehouse_id <> o.warehouse_id OR m.supplier_id <> o.supplier_id
               OR m.moved_units <> l.ordered_units OR (m.status='Closed') <> (l.received_units = l.ordered_units)""",
        'no POs to the company plant': "SELECT purchase_order_id FROM purchase_orders WHERE supplier_id = 50",
        'expected = order date + lead time': """
            SELECT o.purchase_order_id FROM purchase_orders o JOIN suppliers s USING (supplier_id)
            WHERE CAST(o.expected_date AS DATE) - CAST(o.order_date AS DATE) <> s.lead_time_days""",
        'cycle count system qty = balance': """
            SELECT c.cycle_count_id FROM cycle_counts c JOIN stock_balances b USING (warehouse_id, product_id)
            WHERE c.system_quantity <> b.quantity_on_hand""",
        'dispatch store in warehouse region, every dispatch has one': """
            SELECT m.movement_id FROM stock_movements m LEFT JOIN dispatch_destinations d USING (movement_id)
            LEFT JOIN stores s USING (store_id) JOIN warehouses w ON w.warehouse_id=m.warehouse_id
            WHERE m.movement_category='B' AND (d.movement_id IS NULL OR s.region <> w.region)""",
        'counter works at the counted warehouse': """
            SELECT c.cycle_count_id FROM cycle_counts c JOIN employees e ON e.employee_id=c.counted_by_employee_id
            WHERE e.warehouse_id <> c.warehouse_id""",
    },
    'retail_logistics': {
        'every scan location is a hub (or the recipient)': """
            SELECT DISTINCT t.location_name FROM tracking_events t LEFT JOIN hubs h ON h.hub_name=t.location_name
            WHERE h.hub_id IS NULL AND t.location_name <> 'Recipient address'""",
        'delivered attempt time = first Delivered scan': """
            SELECT a.package_id FROM delivery_attempts a JOIN (
              SELECT package_id, min(CAST(scan_time AS TIMESTAMP)) t FROM tracking_events WHERE event_status='Delivered' GROUP BY 1) d USING (package_id)
            WHERE a.attempt_outcome='Delivered' AND CAST(a.attempt_at AS TIMESTAMP) <> d.t""",
        'driver works for the shipment carrier': """
            SELECT a.attempt_id FROM delivery_attempts a JOIN drivers d USING (driver_id)
            JOIN shipment_packages p USING (package_id) JOIN shipments s USING (shipment_id) WHERE d.carrier_id <> s.carrier_id""",
        'carrier invoices = Closed freight by month': """
            SELECT i.carrier_invoice_id FROM carrier_invoices i LEFT JOIN (
              SELECT carrier_id, date_trunc('month', CAST(ship_date AS DATE)) mo, count(*) n, sum(freight_charge) amt
              FROM shipments WHERE status='Closed' GROUP BY 1, 2) s
              ON s.carrier_id=i.carrier_id AND s.mo=CAST(i.invoice_month AS DATE)
            WHERE s.n IS NULL OR s.n <> i.shipment_count OR abs(s.amt - i.invoice_amount) > 0.01""",
        'Lost claims only on undelivered packages': """
            SELECT c.claim_id FROM package_claims c JOIN tracking_events t USING (package_id)
            WHERE c.claim_type='Lost' AND t.event_status='Delivered'""",
        'delivery address belongs to the customer': """
            SELECT d.shipment_id FROM shipment_destinations d JOIN shipments s USING (shipment_id)
            JOIN customer_addresses a ON a.address_id=d.delivery_address_id WHERE a.customer_id <> s.customer_id""",
    },
    'ecommerce': {
        'seller payout = Closed sales by month': """
            SELECT p.payout_id FROM seller_payouts p LEFT JOIN (
              SELECT seller_id, date_trunc('month', CAST(order_date AS DATE)) mo, sum(order_total) g
              FROM orders WHERE order_status='Closed' GROUP BY 1, 2) o
              ON o.seller_id=p.seller_id AND o.mo=CAST(p.payout_month AS DATE)
            WHERE o.g IS NULL OR abs(o.g - p.gross_sales) > 0.01 OR abs(p.gross_sales - p.commission_amount - p.net_payout) > 0.01""",
        'every order line is listed by the order seller': """
            SELECT i.order_item_id FROM order_items i JOIN orders o USING (order_id)
            LEFT JOIN seller_products sp ON sp.seller_id=o.seller_id AND sp.product_id=i.product_id WHERE sp.seller_id IS NULL""",
        'no shipments for Pending orders; Closed all delivered': """
            SELECT o.order_id FROM orders o LEFT JOIN shipments s USING (order_id)
            WHERE (o.order_status='Pending' AND s.order_id IS NOT NULL)
               OR (o.order_status='Closed' AND (s.delivered_at IS NULL))""",
        'WELCOME10 only on first orders': """
            SELECT oc.order_id FROM order_coupons oc JOIN coupons c USING (coupon_id) JOIN orders o USING (order_id)
            WHERE c.coupon_code='WELCOME10' AND o.order_id <> (
              SELECT arg_min(o2.order_id, CAST(o2.placed_at AS TIMESTAMP)) FROM orders o2 WHERE o2.customer_id=o.customer_id)""",
        'refund = qty x line price': """
            SELECT r.return_id FROM returns r JOIN order_items i USING (order_item_id)
            WHERE r.return_status='Refunded' AND abs(r.refund_amount - r.return_quantity*i.unit_price) > 0.005""",
    },
    'brokerage': {
        'position = sum of executions, cost = VWAP': """
            SELECT p.position_id FROM positions p JOIN (
              SELECT o.account_id, o.security_id, sum(e.executed_quantity) q,
                     sum(e.executed_quantity*e.execution_price)/sum(e.executed_quantity) vwap
              FROM executions e JOIN trade_orders o USING (order_id) GROUP BY 1, 2) x USING (account_id, security_id)
            WHERE abs(p.quantity - x.q) > 0.0001 OR abs(p.average_cost - x.vwap) > 0.0001""",
        'execution price within the day range': """
            SELECT e.execution_id FROM executions e JOIN trade_orders o USING (order_id)
            JOIN daily_prices d ON d.security_id=o.security_id AND CAST(d.price_date AS DATE)=CAST(e.executed_at AS TIMESTAMP)::DATE
            WHERE e.execution_price < d.low_price - 0.0001 OR e.execution_price > d.high_price + 0.0001""",
        'ETF trades are commission-free': """
            SELECT c.commission_id FROM commissions c JOIN executions e USING (execution_id) JOIN trade_orders o USING (order_id)
            JOIN securities s USING (security_id) WHERE s.asset_class='ETF' AND c.commission_amount <> 0""",
        'advisor serves the account region': """
            SELECT x.account_id FROM account_advisors x JOIN advisors a USING (advisor_id)
            JOIN brokerage_accounts b USING (account_id) WHERE a.region <> b.region""",
        'one current advisor per account': """
            SELECT account_id FROM account_advisors WHERE end_date IS NULL GROUP BY 1 HAVING count(*) <> 1""",
        'beneficiary shares sum to 100': """
            SELECT account_id FROM account_beneficiaries GROUP BY 1 HAVING sum(share_percent) <> 100""",
        'retirement accounts never on margin': """
            SELECT account_id FROM account_details WHERE account_type='Retirement' AND margin_enabled""",
    },
}


def history_rule(con, slug):
    """The latest status-history row of every event equals its current status."""
    tables = [r[0] for r in con.execute("SELECT view_name FROM duckdb_views() WHERE view_name LIKE '%status_history'").fetchall()]
    out = {}
    for h in tables:
        cols = [c[0] for c in con.execute(f'DESCRIBE {h}').fetchall()]
        key = cols[1]
        event = {'retail': ('orders', 'order_status'), 'banking': ('transactions', 'status'), 'pharma': ('batches', 'status'),
                 'healthcare': ('encounters', 'status'), 'oil': ('shipments', 'status'),
                 'retail_supply_chain': ('stock_movements', 'status'), 'retail_logistics': ('shipments', 'status'),
                 'ecommerce': ('orders', 'order_status'), 'brokerage': ('trade_orders', 'workflow_status')}[slug]
        out[f'{h}: latest status = current status, one row per step'] = f"""
            SELECT e.{key} FROM {event[0]} e LEFT JOIN (
              SELECT {key}, arg_max(to_status, CAST(changed_at AS TIMESTAMP)) last_status, count(*) n FROM {h} GROUP BY 1) x USING ({key})
            WHERE x.last_status IS DISTINCT FROM e.{event[1]}
               OR x.n <> CASE e.{event[1]} WHEN 'Pending' THEN 1 WHEN 'Open' THEN 2 ELSE 3 END"""
    return out


def main():
    failures = 0
    for slug, rules in RULES.items():
        con = duckdb.connect()
        for folder in sorted((ROOT.parent / FOLDERS[slug] / 'lakehouse' / 'parquet').iterdir()):
            con.execute(f"CREATE VIEW {folder.name} AS SELECT * FROM read_parquet('{folder.as_posix()}/*.parquet')")
        for name, sql in {**rules, **history_rule(con, slug)}.items():
            n = con.execute(f'SELECT count(*) FROM ({sql})').fetchone()[0]
            failures += n > 0
            print(f'{"ok  " if n == 0 else "FAIL"} {slug:20s} {name}' + (f'  ({n} rows)' if n else ''))
    print('all rules hold' if not failures else f'{failures} rule(s) broken')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
