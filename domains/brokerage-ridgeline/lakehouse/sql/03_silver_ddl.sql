-- Ridgeline Securities: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS ridgeline_securities.silver;

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.clients (
  client_id INT NOT NULL, client_name STRING, client_reference STRING, email STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.securities (
  security_id INT NOT NULL, security_name STRING, symbol STRING, asset_class STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.brokerage_accounts (
  account_id INT NOT NULL, account_name STRING, account_number STRING, region STRING,
  client_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.trade_orders (
  order_id INT NOT NULL, account_id INT, order_reference STRING,
  routing_category STRING, workflow_status STRING, estimated_value DECIMAL(12,2),
  requested_quantity INT, order_date DATE, submitted_at TIMESTAMP,
  recorded_at TIMESTAMP, note STRING, backup_note STRING, parent_order_id INT,
  security_id INT, side STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.executions (
  execution_id INT NOT NULL, order_id INT, execution_reference STRING,
  executed_quantity DECIMAL(12,4), execution_price DECIMAL(12,4), executed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.client_profiles (
  client_id INT NOT NULL, date_of_birth DATE, phone STRING, tax_id_masked STRING,
  kyc_status STRING, risk_tolerance STRING, investment_objective STRING,
  annual_income_band STRING, client_since DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.client_addresses (
  address_id INT NOT NULL, client_id INT, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.advisors (
  advisor_id INT NOT NULL, first_name STRING, last_name STRING, region STRING,
  license_number STRING, hire_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.account_advisors (
  account_advisor_id INT NOT NULL, account_id INT, advisor_id INT, start_date DATE,
  end_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.account_details (
  account_id INT NOT NULL, account_type STRING, opened_date DATE,
  account_status STRING, margin_enabled BOOLEAN, tax_treatment STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.security_details (
  security_id INT NOT NULL, sector STRING, exchange_code STRING, currency_code STRING,
  listing_date DATE, expense_ratio_percent DECIMAL(5,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.daily_prices (
  price_id INT NOT NULL, security_id INT, price_date DATE, open_price DECIMAL(12,4),
  high_price DECIMAL(12,4), low_price DECIMAL(12,4), close_price DECIMAL(12,4),
  volume INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.commissions (
  commission_id INT NOT NULL, execution_id INT, commission_amount DECIMAL(10,2),
  regulatory_fee DECIMAL(10,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.positions (
  position_id INT NOT NULL, account_id INT, security_id INT, as_of_date DATE,
  quantity DECIMAL(14,4), average_cost DECIMAL(12,4), market_value DECIMAL(14,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.dividends (
  dividend_id INT NOT NULL, security_id INT, ex_date DATE, pay_date DATE,
  amount_per_share DECIMAL(10,4),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.cash_transactions (
  cash_transaction_id INT NOT NULL, account_id INT, transaction_date DATE,
  transaction_type STRING, amount DECIMAL(14,2), description STRING, security_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.account_beneficiaries (
  beneficiary_id INT NOT NULL, account_id INT, full_name STRING, relationship STRING,
  share_percent DECIMAL(5,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS ridgeline_securities.silver.trade_order_status_history (
  status_history_id INT NOT NULL, order_id INT, from_status STRING, to_status STRING,
  changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
