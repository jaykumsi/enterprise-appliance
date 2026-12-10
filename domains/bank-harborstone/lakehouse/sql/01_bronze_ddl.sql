-- Harborstone Bank: Bronze tables (Databricks / Spark SQL).
-- Replace `harborstone_bank` if you use another catalog.
CREATE CATALOG IF NOT EXISTS harborstone_bank;
CREATE SCHEMA IF NOT EXISTS harborstone_bank.landing;
CREATE VOLUME IF NOT EXISTS harborstone_bank.landing.source_data;
CREATE SCHEMA IF NOT EXISTS harborstone_bank.bronze;

-- Bronze keeps every source value as a string, plus the CDC envelope and load metadata.
-- Typing and validation happen in Silver.

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.branches (
  branch_id STRING, branch_name STRING, branch_code STRING, city STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.customers (
  customer_id STRING, customer_name STRING, email STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.accounts (
  account_id STRING, account_name STRING, account_number STRING, region STRING,
  customer_id STRING, branch_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.transactions (
  transaction_id STRING, account_id STRING, reference STRING, transaction_type STRING,
  status STRING, amount STRING, unit_count STRING, transaction_date STRING,
  posted_at STRING, recorded_at STRING, note STRING, backup_note STRING,
  parent_transaction_id STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.loans (
  loan_id STRING, customer_id STRING, account_id STRING, loan_reference STRING,
  principal STRING, annual_rate STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.employees (
  employee_id STRING, branch_id STRING, manager_employee_id STRING, first_name STRING,
  last_name STRING, job_title STRING, email STRING, hire_date STRING,
  termination_date STRING, employment_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.customer_profiles (
  customer_id STRING, date_of_birth STRING, phone STRING, tax_id_masked STRING,
  kyc_status STRING, risk_rating STRING, customer_since STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.customer_addresses (
  address_id STRING, customer_id STRING, address_type STRING, line1 STRING,
  line2 STRING, city STRING, state STRING, postal_code STRING, country_code STRING,
  is_primary STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.credit_scores (
  credit_score_id STRING, customer_id STRING, score_date STRING, bureau STRING,
  score STRING, score_model STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.products (
  product_id STRING, product_code STRING, product_name STRING, product_category STRING,
  base_rate_percent STRING, is_secured STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.account_profiles (
  account_id STRING, product_id STRING, opened_date STRING, account_status STRING,
  currency_code STRING, opening_balance STRING, current_balance STRING,
  overdraft_limit STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.account_holders (
  account_holder_id STRING, account_id STRING, customer_id STRING, holder_role STRING,
  ownership_percent STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.cards (
  card_id STRING, account_id STRING, customer_id STRING, card_type STRING,
  card_number_masked STRING, credit_limit STRING, issued_date STRING,
  expiry_date STRING, card_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.merchants (
  merchant_id STRING, merchant_name STRING, merchant_category STRING,
  category_code STRING, city STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.card_transactions (
  card_transaction_id STRING, card_id STRING, merchant_id STRING,
  transaction_at STRING, amount STRING, authorization_status STRING,
  is_fraud_flagged STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.loan_terms (
  loan_id STRING, product_id STRING, origination_date STRING, term_months STRING,
  monthly_payment STRING, maturity_date STRING, loan_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.loan_payments (
  loan_payment_id STRING, loan_id STRING, due_date STRING, amount_due STRING,
  paid_date STRING, amount_paid STRING, payment_status STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.loan_collateral (
  collateral_id STRING, loan_id STRING, collateral_type STRING, description STRING,
  appraised_value STRING, appraisal_date STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS harborstone_bank.bronze.transaction_status_history (
  status_history_id STRING, transaction_id STRING, from_status STRING,
  to_status STRING, changed_at STRING,
  op STRING, source_updated_at STRING, source_system STRING, source_batch_id STRING,
  bronze_ingested_at TIMESTAMP, source_file STRING
) USING DELTA;
