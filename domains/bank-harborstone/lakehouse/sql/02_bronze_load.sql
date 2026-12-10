-- Harborstone Bank: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/harborstone_bank/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO harborstone_bank.bronze.branches
FROM (
  SELECT
    CAST(branch_id AS STRING) branch_id, CAST(branch_name AS STRING) branch_name,
    CAST(branch_code AS STRING) branch_code, CAST(city AS STRING) city, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/csv/branches'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.customers
FROM (
  SELECT
    CAST(customer_id AS STRING) customer_id,
    CAST(customer_name AS STRING) customer_name, CAST(email AS STRING) email, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/json/customers'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.accounts
FROM (
  SELECT
    CAST(account_id AS STRING) account_id, CAST(account_name AS STRING) account_name,
    CAST(account_number AS STRING) account_number, CAST(region AS STRING) region,
    CAST(customer_id AS STRING) customer_id, CAST(branch_id AS STRING) branch_id, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/parquet/accounts'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.transactions
FROM (
  SELECT
    CAST(transaction_id AS STRING) transaction_id,
    CAST(account_id AS STRING) account_id, CAST(reference AS STRING) reference,
    CAST(transaction_type AS STRING) transaction_type, CAST(status AS STRING) status,
    CAST(amount AS STRING) amount, CAST(unit_count AS STRING) unit_count,
    CAST(transaction_date AS STRING) transaction_date,
    CAST(posted_at AS STRING) posted_at, CAST(recorded_at AS STRING) recorded_at,
    CAST(note AS STRING) note, CAST(backup_note AS STRING) backup_note,
    CAST(parent_transaction_id AS STRING) parent_transaction_id, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/csv/transactions'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.loans
FROM (
  SELECT
    CAST(loan_id AS STRING) loan_id, CAST(customer_id AS STRING) customer_id,
    CAST(account_id AS STRING) account_id,
    CAST(loan_reference AS STRING) loan_reference, CAST(principal AS STRING) principal,
    CAST(annual_rate AS STRING) annual_rate, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/json/loans'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.employees
FROM (
  SELECT
    CAST(employee_id AS STRING) employee_id, CAST(branch_id AS STRING) branch_id,
    CAST(manager_employee_id AS STRING) manager_employee_id,
    CAST(first_name AS STRING) first_name, CAST(last_name AS STRING) last_name,
    CAST(job_title AS STRING) job_title, CAST(email AS STRING) email,
    CAST(hire_date AS STRING) hire_date,
    CAST(termination_date AS STRING) termination_date,
    CAST(employment_status AS STRING) employment_status, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/parquet/employees'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.customer_profiles
FROM (
  SELECT
    CAST(customer_id AS STRING) customer_id,
    CAST(date_of_birth AS STRING) date_of_birth, CAST(phone AS STRING) phone,
    CAST(tax_id_masked AS STRING) tax_id_masked, CAST(kyc_status AS STRING) kyc_status,
    CAST(risk_rating AS STRING) risk_rating,
    CAST(customer_since AS STRING) customer_since, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/csv/customer_profiles'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.customer_addresses
FROM (
  SELECT
    CAST(address_id AS STRING) address_id, CAST(customer_id AS STRING) customer_id,
    CAST(address_type AS STRING) address_type, CAST(line1 AS STRING) line1,
    CAST(line2 AS STRING) line2, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(postal_code AS STRING) postal_code,
    CAST(country_code AS STRING) country_code, CAST(is_primary AS STRING) is_primary,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/json/customer_addresses'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.credit_scores
FROM (
  SELECT
    CAST(credit_score_id AS STRING) credit_score_id,
    CAST(customer_id AS STRING) customer_id, CAST(score_date AS STRING) score_date,
    CAST(bureau AS STRING) bureau, CAST(score AS STRING) score,
    CAST(score_model AS STRING) score_model, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/parquet/credit_scores'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.products
FROM (
  SELECT
    CAST(product_id AS STRING) product_id, CAST(product_code AS STRING) product_code,
    CAST(product_name AS STRING) product_name,
    CAST(product_category AS STRING) product_category,
    CAST(base_rate_percent AS STRING) base_rate_percent,
    CAST(is_secured AS STRING) is_secured, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/csv/products'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.account_profiles
FROM (
  SELECT
    CAST(account_id AS STRING) account_id, CAST(product_id AS STRING) product_id,
    CAST(opened_date AS STRING) opened_date,
    CAST(account_status AS STRING) account_status,
    CAST(currency_code AS STRING) currency_code,
    CAST(opening_balance AS STRING) opening_balance,
    CAST(current_balance AS STRING) current_balance,
    CAST(overdraft_limit AS STRING) overdraft_limit, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/json/account_profiles'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.account_holders
FROM (
  SELECT
    CAST(account_holder_id AS STRING) account_holder_id,
    CAST(account_id AS STRING) account_id, CAST(customer_id AS STRING) customer_id,
    CAST(holder_role AS STRING) holder_role,
    CAST(ownership_percent AS STRING) ownership_percent, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/parquet/account_holders'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.cards
FROM (
  SELECT
    CAST(card_id AS STRING) card_id, CAST(account_id AS STRING) account_id,
    CAST(customer_id AS STRING) customer_id, CAST(card_type AS STRING) card_type,
    CAST(card_number_masked AS STRING) card_number_masked,
    CAST(credit_limit AS STRING) credit_limit, CAST(issued_date AS STRING) issued_date,
    CAST(expiry_date AS STRING) expiry_date, CAST(card_status AS STRING) card_status,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/csv/cards'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.merchants
FROM (
  SELECT
    CAST(merchant_id AS STRING) merchant_id,
    CAST(merchant_name AS STRING) merchant_name,
    CAST(merchant_category AS STRING) merchant_category,
    CAST(category_code AS STRING) category_code, CAST(city AS STRING) city, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/json/merchants'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.card_transactions
FROM (
  SELECT
    CAST(card_transaction_id AS STRING) card_transaction_id,
    CAST(card_id AS STRING) card_id, CAST(merchant_id AS STRING) merchant_id,
    CAST(transaction_at AS STRING) transaction_at, CAST(amount AS STRING) amount,
    CAST(authorization_status AS STRING) authorization_status,
    CAST(is_fraud_flagged AS STRING) is_fraud_flagged, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/parquet/card_transactions'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.loan_terms
FROM (
  SELECT
    CAST(loan_id AS STRING) loan_id, CAST(product_id AS STRING) product_id,
    CAST(origination_date AS STRING) origination_date,
    CAST(term_months AS STRING) term_months,
    CAST(monthly_payment AS STRING) monthly_payment,
    CAST(maturity_date AS STRING) maturity_date,
    CAST(loan_status AS STRING) loan_status, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/csv/loan_terms'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.loan_payments
FROM (
  SELECT
    CAST(loan_payment_id AS STRING) loan_payment_id, CAST(loan_id AS STRING) loan_id,
    CAST(due_date AS STRING) due_date, CAST(amount_due AS STRING) amount_due,
    CAST(paid_date AS STRING) paid_date, CAST(amount_paid AS STRING) amount_paid,
    CAST(payment_status AS STRING) payment_status, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/json/loan_payments'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.loan_collateral
FROM (
  SELECT
    CAST(collateral_id AS STRING) collateral_id, CAST(loan_id AS STRING) loan_id,
    CAST(collateral_type AS STRING) collateral_type,
    CAST(description AS STRING) description,
    CAST(appraised_value AS STRING) appraised_value,
    CAST(appraisal_date AS STRING) appraisal_date, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/parquet/loan_collateral'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO harborstone_bank.bronze.transaction_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(transaction_id AS STRING) transaction_id,
    CAST(from_status AS STRING) from_status, CAST(to_status AS STRING) to_status,
    CAST(changed_at AS STRING) changed_at, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/harborstone_bank/landing/source_data/csv/transaction_status_history'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'branches' table_name, count(*) row_count FROM harborstone_bank.bronze.branches
UNION ALL
SELECT 'customers' table_name, count(*) row_count FROM harborstone_bank.bronze.customers
UNION ALL
SELECT 'accounts' table_name, count(*) row_count FROM harborstone_bank.bronze.accounts
UNION ALL
SELECT 'transactions' table_name, count(*) row_count FROM harborstone_bank.bronze.transactions
UNION ALL
SELECT 'loans' table_name, count(*) row_count FROM harborstone_bank.bronze.loans
UNION ALL
SELECT 'employees' table_name, count(*) row_count FROM harborstone_bank.bronze.employees
UNION ALL
SELECT 'customer_profiles' table_name, count(*) row_count FROM harborstone_bank.bronze.customer_profiles
UNION ALL
SELECT 'customer_addresses' table_name, count(*) row_count FROM harborstone_bank.bronze.customer_addresses
UNION ALL
SELECT 'credit_scores' table_name, count(*) row_count FROM harborstone_bank.bronze.credit_scores
UNION ALL
SELECT 'products' table_name, count(*) row_count FROM harborstone_bank.bronze.products
UNION ALL
SELECT 'account_profiles' table_name, count(*) row_count FROM harborstone_bank.bronze.account_profiles
UNION ALL
SELECT 'account_holders' table_name, count(*) row_count FROM harborstone_bank.bronze.account_holders
UNION ALL
SELECT 'cards' table_name, count(*) row_count FROM harborstone_bank.bronze.cards
UNION ALL
SELECT 'merchants' table_name, count(*) row_count FROM harborstone_bank.bronze.merchants
UNION ALL
SELECT 'card_transactions' table_name, count(*) row_count FROM harborstone_bank.bronze.card_transactions
UNION ALL
SELECT 'loan_terms' table_name, count(*) row_count FROM harborstone_bank.bronze.loan_terms
UNION ALL
SELECT 'loan_payments' table_name, count(*) row_count FROM harborstone_bank.bronze.loan_payments
UNION ALL
SELECT 'loan_collateral' table_name, count(*) row_count FROM harborstone_bank.bronze.loan_collateral
UNION ALL
SELECT 'transaction_status_history' table_name, count(*) row_count FROM harborstone_bank.bronze.transaction_status_history;
