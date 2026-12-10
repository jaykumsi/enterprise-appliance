-- Harborstone Bank: Bronze to Silver CDC merge. Safe to rerun.
--   I/U: insert or replace with the latest image per key
--   D  : keep the row with is_deleted = true (soft delete)
-- Only a newer source_updated_at replaces a Silver row, so replaying a batch changes nothing.
-- Timestamps without an offset are UTC.

CREATE OR REPLACE TEMP VIEW stg_branches AS
SELECT
  try_cast(branch_id AS INT) AS branch_id,
  nullif(trim(branch_name), '') AS branch_name,
  nullif(trim(branch_code), '') AS branch_code, nullif(trim(city), '') AS city,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.branches
WHERE try_cast(branch_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(branch_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.branches t USING stg_branches s ON t.branch_id = s.branch_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_customers AS
SELECT
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(customer_name), '') AS customer_name, nullif(trim(email), '') AS email,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.customers
WHERE try_cast(customer_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(customer_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.customers t USING stg_customers s ON t.customer_id = s.customer_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_accounts AS
SELECT
  try_cast(account_id AS INT) AS account_id,
  nullif(trim(account_name), '') AS account_name,
  nullif(trim(account_number), '') AS account_number,
  nullif(trim(region), '') AS region, try_cast(customer_id AS INT) AS customer_id,
  try_cast(branch_id AS INT) AS branch_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.accounts
WHERE try_cast(account_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(account_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.accounts t USING stg_accounts s ON t.account_id = s.account_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_transactions AS
SELECT
  try_cast(transaction_id AS INT) AS transaction_id,
  try_cast(account_id AS INT) AS account_id, nullif(trim(reference), '') AS reference,
  nullif(trim(transaction_type), '') AS transaction_type,
  nullif(trim(status), '') AS status, try_cast(amount AS DECIMAL(12,2)) AS amount,
  try_cast(unit_count AS INT) AS unit_count,
  try_cast(transaction_date AS DATE) AS transaction_date,
  try_cast(posted_at AS TIMESTAMP) AS posted_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_transaction_id AS INT) AS parent_transaction_id,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.transactions
WHERE try_cast(transaction_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(transaction_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.transactions t USING stg_transactions s ON t.transaction_id = s.transaction_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_loans AS
SELECT
  try_cast(loan_id AS INT) AS loan_id, try_cast(customer_id AS INT) AS customer_id,
  try_cast(account_id AS INT) AS account_id,
  nullif(trim(loan_reference), '') AS loan_reference,
  try_cast(principal AS DECIMAL(12,2)) AS principal,
  try_cast(annual_rate AS DECIMAL(5,2)) AS annual_rate, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.loans
WHERE try_cast(loan_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(loan_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.loans t USING stg_loans s ON t.loan_id = s.loan_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_employees AS
SELECT
  try_cast(employee_id AS INT) AS employee_id, try_cast(branch_id AS INT) AS branch_id,
  try_cast(manager_employee_id AS INT) AS manager_employee_id,
  nullif(trim(first_name), '') AS first_name, nullif(trim(last_name), '') AS last_name,
  nullif(trim(job_title), '') AS job_title, nullif(trim(email), '') AS email,
  try_cast(hire_date AS DATE) AS hire_date,
  try_cast(termination_date AS DATE) AS termination_date,
  nullif(trim(employment_status), '') AS employment_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.employees
WHERE try_cast(employee_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(employee_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.employees t USING stg_employees s ON t.employee_id = s.employee_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_customer_profiles AS
SELECT
  try_cast(customer_id AS INT) AS customer_id,
  try_cast(date_of_birth AS DATE) AS date_of_birth, nullif(trim(phone), '') AS phone,
  nullif(trim(tax_id_masked), '') AS tax_id_masked,
  nullif(trim(kyc_status), '') AS kyc_status,
  nullif(trim(risk_rating), '') AS risk_rating,
  try_cast(customer_since AS DATE) AS customer_since, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.customer_profiles
WHERE try_cast(customer_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(customer_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.customer_profiles t USING stg_customer_profiles s ON t.customer_id = s.customer_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_customer_addresses AS
SELECT
  try_cast(address_id AS INT) AS address_id,
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(address_type), '') AS address_type, nullif(trim(line1), '') AS line1,
  nullif(trim(line2), '') AS line2, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(postal_code), '') AS postal_code,
  nullif(trim(country_code), '') AS country_code,
  try_cast(is_primary AS BOOLEAN) AS is_primary, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.customer_addresses
WHERE try_cast(address_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(address_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.customer_addresses t USING stg_customer_addresses s ON t.address_id = s.address_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_credit_scores AS
SELECT
  try_cast(credit_score_id AS INT) AS credit_score_id,
  try_cast(customer_id AS INT) AS customer_id,
  try_cast(score_date AS DATE) AS score_date, nullif(trim(bureau), '') AS bureau,
  try_cast(score AS INT) AS score, nullif(trim(score_model), '') AS score_model,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.credit_scores
WHERE try_cast(credit_score_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(credit_score_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.credit_scores t USING stg_credit_scores s ON t.credit_score_id = s.credit_score_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_products AS
SELECT
  try_cast(product_id AS INT) AS product_id,
  nullif(trim(product_code), '') AS product_code,
  nullif(trim(product_name), '') AS product_name,
  nullif(trim(product_category), '') AS product_category,
  try_cast(base_rate_percent AS DECIMAL(5,2)) AS base_rate_percent,
  try_cast(is_secured AS BOOLEAN) AS is_secured, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.products
WHERE try_cast(product_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(product_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.products t USING stg_products s ON t.product_id = s.product_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_account_profiles AS
SELECT
  try_cast(account_id AS INT) AS account_id, try_cast(product_id AS INT) AS product_id,
  try_cast(opened_date AS DATE) AS opened_date,
  nullif(trim(account_status), '') AS account_status,
  nullif(trim(currency_code), '') AS currency_code,
  try_cast(opening_balance AS DECIMAL(14,2)) AS opening_balance,
  try_cast(current_balance AS DECIMAL(14,2)) AS current_balance,
  try_cast(overdraft_limit AS DECIMAL(12,2)) AS overdraft_limit,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.account_profiles
WHERE try_cast(account_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(account_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.account_profiles t USING stg_account_profiles s ON t.account_id = s.account_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_account_holders AS
SELECT
  try_cast(account_holder_id AS INT) AS account_holder_id,
  try_cast(account_id AS INT) AS account_id,
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(holder_role), '') AS holder_role,
  try_cast(ownership_percent AS DECIMAL(5,2)) AS ownership_percent,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.account_holders
WHERE try_cast(account_holder_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(account_holder_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.account_holders t USING stg_account_holders s ON t.account_holder_id = s.account_holder_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_cards AS
SELECT
  try_cast(card_id AS INT) AS card_id, try_cast(account_id AS INT) AS account_id,
  try_cast(customer_id AS INT) AS customer_id,
  nullif(trim(card_type), '') AS card_type,
  nullif(trim(card_number_masked), '') AS card_number_masked,
  try_cast(credit_limit AS DECIMAL(12,2)) AS credit_limit,
  try_cast(issued_date AS DATE) AS issued_date,
  try_cast(expiry_date AS DATE) AS expiry_date,
  nullif(trim(card_status), '') AS card_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.cards
WHERE try_cast(card_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(card_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.cards t USING stg_cards s ON t.card_id = s.card_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_merchants AS
SELECT
  try_cast(merchant_id AS INT) AS merchant_id,
  nullif(trim(merchant_name), '') AS merchant_name,
  nullif(trim(merchant_category), '') AS merchant_category,
  nullif(trim(category_code), '') AS category_code, nullif(trim(city), '') AS city,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.merchants
WHERE try_cast(merchant_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(merchant_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.merchants t USING stg_merchants s ON t.merchant_id = s.merchant_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_card_transactions AS
SELECT
  try_cast(card_transaction_id AS INT) AS card_transaction_id,
  try_cast(card_id AS INT) AS card_id, try_cast(merchant_id AS INT) AS merchant_id,
  try_cast(transaction_at AS TIMESTAMP) AS transaction_at,
  try_cast(amount AS DECIMAL(12,2)) AS amount,
  nullif(trim(authorization_status), '') AS authorization_status,
  try_cast(is_fraud_flagged AS BOOLEAN) AS is_fraud_flagged, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.card_transactions
WHERE try_cast(card_transaction_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(card_transaction_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.card_transactions t USING stg_card_transactions s ON t.card_transaction_id = s.card_transaction_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_loan_terms AS
SELECT
  try_cast(loan_id AS INT) AS loan_id, try_cast(product_id AS INT) AS product_id,
  try_cast(origination_date AS DATE) AS origination_date,
  try_cast(term_months AS INT) AS term_months,
  try_cast(monthly_payment AS DECIMAL(12,2)) AS monthly_payment,
  try_cast(maturity_date AS DATE) AS maturity_date,
  nullif(trim(loan_status), '') AS loan_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.loan_terms
WHERE try_cast(loan_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(loan_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.loan_terms t USING stg_loan_terms s ON t.loan_id = s.loan_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_loan_payments AS
SELECT
  try_cast(loan_payment_id AS INT) AS loan_payment_id,
  try_cast(loan_id AS INT) AS loan_id, try_cast(due_date AS DATE) AS due_date,
  try_cast(amount_due AS DECIMAL(12,2)) AS amount_due,
  try_cast(paid_date AS DATE) AS paid_date,
  try_cast(amount_paid AS DECIMAL(12,2)) AS amount_paid,
  nullif(trim(payment_status), '') AS payment_status, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.loan_payments
WHERE try_cast(loan_payment_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(loan_payment_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.loan_payments t USING stg_loan_payments s ON t.loan_payment_id = s.loan_payment_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_loan_collateral AS
SELECT
  try_cast(collateral_id AS INT) AS collateral_id, try_cast(loan_id AS INT) AS loan_id,
  nullif(trim(collateral_type), '') AS collateral_type,
  nullif(trim(description), '') AS description,
  try_cast(appraised_value AS DECIMAL(14,2)) AS appraised_value,
  try_cast(appraisal_date AS DATE) AS appraisal_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.loan_collateral
WHERE try_cast(collateral_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(collateral_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.loan_collateral t USING stg_loan_collateral s ON t.collateral_id = s.collateral_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_transaction_status_history AS
SELECT
  try_cast(status_history_id AS INT) AS status_history_id,
  try_cast(transaction_id AS INT) AS transaction_id,
  nullif(trim(from_status), '') AS from_status,
  nullif(trim(to_status), '') AS to_status,
  try_cast(changed_at AS TIMESTAMP) AS changed_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM harborstone_bank.bronze.transaction_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO harborstone_bank.silver.transaction_status_history t USING stg_transaction_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
