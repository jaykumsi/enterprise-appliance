-- Ridgeline Securities: Bronze tables (Databricks / Spark SQL).
-- Replace `ridgeline_securities` if you use another catalog.
CREATE CATALOG IF NOT EXISTS ridgeline_securities;
CREATE SCHEMA IF NOT EXISTS ridgeline_securities.landing;
CREATE VOLUME IF NOT EXISTS ridgeline_securities.landing.source_data;
CREATE SCHEMA IF NOT EXISTS ridgeline_securities.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.clients (
  client_id STRING, client_name STRING, client_reference STRING, email STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.securities (
  security_id STRING, security_name STRING, symbol STRING, asset_class STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.brokerage_accounts (
  account_id STRING, account_name STRING, account_number STRING, region STRING,
  client_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.trade_orders (
  order_id STRING, account_id STRING, order_reference STRING, routing_category STRING,
  workflow_status STRING, estimated_value STRING, requested_quantity STRING,
  order_date STRING, submitted_at STRING, recorded_at STRING, note STRING,
  backup_note STRING, parent_order_id STRING, security_id STRING, side STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.executions (
  execution_id STRING, order_id STRING, execution_reference STRING,
  executed_quantity STRING, execution_price STRING, executed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.client_profiles (
  client_id STRING, date_of_birth STRING, phone STRING, tax_id_masked STRING,
  kyc_status STRING, risk_tolerance STRING, investment_objective STRING,
  annual_income_band STRING, client_since STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.client_addresses (
  address_id STRING, client_id STRING, address_type STRING, line1 STRING, line2 STRING,
  city STRING, state STRING, postal_code STRING, country_code STRING, is_primary STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.advisors (
  advisor_id STRING, first_name STRING, last_name STRING, region STRING,
  license_number STRING, hire_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.account_advisors (
  account_advisor_id STRING, account_id STRING, advisor_id STRING, start_date STRING,
  end_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.account_details (
  account_id STRING, account_type STRING, opened_date STRING, account_status STRING,
  margin_enabled STRING, tax_treatment STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.security_details (
  security_id STRING, sector STRING, exchange_code STRING, currency_code STRING,
  listing_date STRING, expense_ratio_percent STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.daily_prices (
  price_id STRING, security_id STRING, price_date STRING, open_price STRING,
  high_price STRING, low_price STRING, close_price STRING, volume STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.commissions (
  commission_id STRING, execution_id STRING, commission_amount STRING,
  regulatory_fee STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.positions (
  position_id STRING, account_id STRING, security_id STRING, as_of_date STRING,
  quantity STRING, average_cost STRING, market_value STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.dividends (
  dividend_id STRING, security_id STRING, ex_date STRING, pay_date STRING,
  amount_per_share STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.cash_transactions (
  cash_transaction_id STRING, account_id STRING, transaction_date STRING,
  transaction_type STRING, amount STRING, description STRING, security_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.account_beneficiaries (
  beneficiary_id STRING, account_id STRING, full_name STRING, relationship STRING,
  share_percent STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS ridgeline_securities.bronze.trade_order_status_history (
  status_history_id STRING, order_id STRING, from_status STRING, to_status STRING,
  changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
