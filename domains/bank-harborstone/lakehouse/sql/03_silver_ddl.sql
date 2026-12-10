-- Harborstone Bank: Silver tables. Typed, deduplicated current state per business key.
-- Change Data Feed keeps row-level history for downstream Gold jobs.
CREATE SCHEMA IF NOT EXISTS harborstone_bank.silver;

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.branches (
  branch_id INT NOT NULL, branch_name STRING, branch_code STRING, city STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.customers (
  customer_id INT NOT NULL, customer_name STRING, email STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.accounts (
  account_id INT NOT NULL, account_name STRING, account_number STRING, region STRING,
  customer_id INT, branch_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.transactions (
  transaction_id INT NOT NULL, account_id INT, reference STRING,
  transaction_type STRING, status STRING, amount DECIMAL(12,2), unit_count INT,
  transaction_date DATE, posted_at TIMESTAMP, recorded_at TIMESTAMP, note STRING,
  backup_note STRING, parent_transaction_id INT,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.loans (
  loan_id INT NOT NULL, customer_id INT, account_id INT, loan_reference STRING,
  principal DECIMAL(12,2), annual_rate DECIMAL(5,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.employees (
  employee_id INT NOT NULL, branch_id INT, manager_employee_id INT, first_name STRING,
  last_name STRING, job_title STRING, email STRING, hire_date DATE,
  termination_date DATE, employment_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.customer_profiles (
  customer_id INT NOT NULL, date_of_birth DATE, phone STRING, tax_id_masked STRING,
  kyc_status STRING, risk_rating STRING, customer_since DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.customer_addresses (
  address_id INT NOT NULL, customer_id INT, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.credit_scores (
  credit_score_id INT NOT NULL, customer_id INT, score_date DATE, bureau STRING,
  score INT, score_model STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.products (
  product_id INT NOT NULL, product_code STRING, product_name STRING,
  product_category STRING, base_rate_percent DECIMAL(5,2), is_secured BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.account_profiles (
  account_id INT NOT NULL, product_id INT, opened_date DATE, account_status STRING,
  currency_code STRING, opening_balance DECIMAL(14,2), current_balance DECIMAL(14,2),
  overdraft_limit DECIMAL(12,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.account_holders (
  account_holder_id INT NOT NULL, account_id INT, customer_id INT, holder_role STRING,
  ownership_percent DECIMAL(5,2),
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.cards (
  card_id INT NOT NULL, account_id INT, customer_id INT, card_type STRING,
  card_number_masked STRING, credit_limit DECIMAL(12,2), issued_date DATE,
  expiry_date DATE, card_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.merchants (
  merchant_id INT NOT NULL, merchant_name STRING, merchant_category STRING,
  category_code STRING, city STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.card_transactions (
  card_transaction_id INT NOT NULL, card_id INT, merchant_id INT,
  transaction_at TIMESTAMP, amount DECIMAL(12,2), authorization_status STRING,
  is_fraud_flagged BOOLEAN,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.loan_terms (
  loan_id INT NOT NULL, product_id INT, origination_date DATE, term_months INT,
  monthly_payment DECIMAL(12,2), maturity_date DATE, loan_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.loan_payments (
  loan_payment_id INT NOT NULL, loan_id INT, due_date DATE, amount_due DECIMAL(12,2),
  paid_date DATE, amount_paid DECIMAL(12,2), payment_status STRING,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.loan_collateral (
  collateral_id INT NOT NULL, loan_id INT, collateral_type STRING, description STRING,
  appraised_value DECIMAL(14,2), appraisal_date DATE,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);

CREATE TABLE IF NOT EXISTS harborstone_bank.silver.transaction_status_history (
  status_history_id INT NOT NULL, transaction_id INT, from_status STRING,
  to_status STRING, changed_at TIMESTAMP,
  is_deleted BOOLEAN, source_updated_at TIMESTAMP, source_system STRING, source_batch_id STRING,
  silver_updated_at TIMESTAMP
) USING DELTA TBLPROPERTIES (delta.enableChangeDataFeed = true);
