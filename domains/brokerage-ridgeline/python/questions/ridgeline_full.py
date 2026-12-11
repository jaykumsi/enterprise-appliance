"""Ridgeline Securities: the full source system, as Python data.

Copy this file AND ridgeline_full.json.gz next to your answer files and use:  from ridgeline_full import *
The 21,914 rows are stored compressed in ridgeline_full.json.gz; this module loads them on import.
Every table is a list of dicts (one dict per row). Column names are snake_case versions of the SQL
Server columns. Money and measurements are float, flags are bool, dates are ISO strings
('2024-01-31') and timestamps are ISO strings ('2024-01-31T09:15:00') that
datetime.fromisoformat() reads. Missing values are None. Treat the data as read-only.

Tables (rows): columns
    CLIENTS (100): client_id, client_name, client_reference, email
        Synthetic individual brokerage clients; each can hold multiple accounts.
    SECURITIES (50): security_id, security_name, symbol, asset_class
        Fictitious stock and ETF instruments with unique symbols.
    BROKERAGE_ACCOUNTS (100): account_id, account_name, account_number, region, client_id
        Each brokerage account belongs to one client; Region is the servicing region.
    TRADE_ORDERS (240): order_id, account_id, order_reference, routing_category, workflow_status, estimated_value, requested_quantity, order_date, submitted_at, recorded_at, note, backup_note, parent_order_id, security_id, side
        The main business event. The optional parent ID links an event to a related earlier event.
    EXECUTIONS (304): execution_id, order_id, execution_reference, executed_quantity, execution_price, executed_at
        Individual partial fills. Total fills must not exceed the requested order quantity; this cross-row rule is validated by reconciliation.
    CLIENT_PROFILES (100): client_id, date_of_birth, phone, tax_id_masked, kyc_status, risk_tolerance, investment_objective, annual_income_band, client_since
        Suitability profile (1:1 with clients). client_since = the earliest account opened_date.
    CLIENT_ADDRESSES (134): address_id, client_id, address_type, line1, line2, city, state, postal_code, country_code, is_primary
        Postal addresses. Each client has exactly one primary address (Home); about 30% also have a Mailing address.
    ADVISORS (20): advisor_id, first_name, last_name, region, license_number, hire_date
        Financial advisors, five per region.
    ACCOUNT_ADVISORS (117): account_advisor_id, account_id, advisor_id, start_date, end_date
        Advisor assignment history (type-2 style). The current advisor has end_date NULL; about 15% of accounts changed advisor on 2024-07-01. Advisors serve their own region.
    ACCOUNT_DETAILS (100): account_id, account_type, opened_date, account_status, margin_enabled, tax_treatment
        Account details (1:1). Retirement accounts are tax-deferred and never margin-enabled.
    SECURITY_DETAILS (50): security_id, sector, exchange_code, currency_code, listing_date, expense_ratio_percent
        Sector and listing details (1:1 with securities). Only ETFs have an expense ratio. RDX is a fictional exchange.
    DAILY_PRICES (18300): price_id, security_id, price_date, open_price, high_price, low_price, close_price, volume
        Daily OHLC prices for every calendar day of 2024 (this fictional market trades daily). Every execution price lies between that day's low_price and high_price.
    COMMISSIONS (304): commission_id, execution_id, commission_amount, regulatory_fee
        Charges per execution: ETFs trade commission-free; stocks pay 0.05% of notional with a 1.00 minimum. Execution prices exclude these charges.
    POSITIONS (225): position_id, account_id, security_id, as_of_date, quantity, average_cost, market_value
        Holdings on 2024-12-31. quantity = sum of executed quantity per account and security (all orders are buys); average_cost = the quantity-weighted execution price; market_value = quantity × the 2024-12-31 close.
    DIVIDENDS (48): dividend_id, security_id, ex_date, pay_date, amount_per_share
        Quarterly cash dividends declared by dividend-paying stocks.
    CASH_TRANSACTIONS (1004): cash_transaction_id, account_id, transaction_date, transaction_type, amount, description, security_id
        Cash movements. Accounts are funded before their first trade. Dividend amount = shares held before the ex_date × amount_per_share, paid on pay_date. Amounts are unsigned: deposits and dividends add cash, fees remove it.
    ACCOUNT_BENEFICIARIES (46): beneficiary_id, account_id, full_name, relationship, share_percent
        Beneficiaries of retirement accounts. Shares per account sum to 100.
    TRADE_ORDER_STATUS_HISTORY (672): status_history_id, order_id, from_status, to_status, changed_at
        Workflow history of trade orders: Pending → Open → Closed. The latest row per trade order matches its current status. This is the administrative workflow; derive fill status from executed quantities.
"""

import gzip as _gzip
import json as _json
from pathlib import Path as _Path

_DATA = _json.loads(_gzip.decompress(_Path(__file__).with_name("ridgeline_full.json.gz").read_bytes()))

CLIENTS = _DATA["CLIENTS"]
SECURITIES = _DATA["SECURITIES"]
BROKERAGE_ACCOUNTS = _DATA["BROKERAGE_ACCOUNTS"]
TRADE_ORDERS = _DATA["TRADE_ORDERS"]
EXECUTIONS = _DATA["EXECUTIONS"]
CLIENT_PROFILES = _DATA["CLIENT_PROFILES"]
CLIENT_ADDRESSES = _DATA["CLIENT_ADDRESSES"]
ADVISORS = _DATA["ADVISORS"]
ACCOUNT_ADVISORS = _DATA["ACCOUNT_ADVISORS"]
ACCOUNT_DETAILS = _DATA["ACCOUNT_DETAILS"]
SECURITY_DETAILS = _DATA["SECURITY_DETAILS"]
DAILY_PRICES = _DATA["DAILY_PRICES"]
COMMISSIONS = _DATA["COMMISSIONS"]
POSITIONS = _DATA["POSITIONS"]
DIVIDENDS = _DATA["DIVIDENDS"]
CASH_TRANSACTIONS = _DATA["CASH_TRANSACTIONS"]
ACCOUNT_BENEFICIARIES = _DATA["ACCOUNT_BENEFICIARIES"]
TRADE_ORDER_STATUS_HISTORY = _DATA["TRADE_ORDER_STATUS_HISTORY"]

del _DATA
