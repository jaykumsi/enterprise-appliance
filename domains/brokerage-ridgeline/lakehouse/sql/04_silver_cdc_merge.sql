-- Ridgeline Securities: Bronze to Silver CDC merge. Safe to rerun.
--   I/U: insert or replace with the latest image per key
--   D  : keep the row with is_deleted = true (soft delete)
-- Only a newer source_updated_at replaces a Silver row, so replaying a batch changes nothing.
-- Timestamps without an offset are UTC.

CREATE OR REPLACE TEMP VIEW stg_clients AS
SELECT
  try_cast(client_id AS INT) AS client_id,
  nullif(trim(client_name), '') AS client_name,
  nullif(trim(client_reference), '') AS client_reference,
  nullif(trim(email), '') AS email, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.clients
WHERE try_cast(client_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(client_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.clients t USING stg_clients s ON t.client_id = s.client_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_securities AS
SELECT
  try_cast(security_id AS INT) AS security_id,
  nullif(trim(security_name), '') AS security_name, nullif(trim(symbol), '') AS symbol,
  nullif(trim(asset_class), '') AS asset_class, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.securities
WHERE try_cast(security_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(security_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.securities t USING stg_securities s ON t.security_id = s.security_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_brokerage_accounts AS
SELECT
  try_cast(account_id AS INT) AS account_id,
  nullif(trim(account_name), '') AS account_name,
  nullif(trim(account_number), '') AS account_number,
  nullif(trim(region), '') AS region, try_cast(client_id AS INT) AS client_id,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.brokerage_accounts
WHERE try_cast(account_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(account_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.brokerage_accounts t USING stg_brokerage_accounts s ON t.account_id = s.account_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_trade_orders AS
SELECT
  try_cast(order_id AS INT) AS order_id, try_cast(account_id AS INT) AS account_id,
  nullif(trim(order_reference), '') AS order_reference,
  nullif(trim(routing_category), '') AS routing_category,
  nullif(trim(workflow_status), '') AS workflow_status,
  try_cast(estimated_value AS DECIMAL(12,2)) AS estimated_value,
  try_cast(requested_quantity AS INT) AS requested_quantity,
  try_cast(order_date AS DATE) AS order_date,
  try_cast(submitted_at AS TIMESTAMP) AS submitted_at,
  try_cast(recorded_at AS TIMESTAMP) AS recorded_at, nullif(trim(note), '') AS note,
  nullif(trim(backup_note), '') AS backup_note,
  try_cast(parent_order_id AS INT) AS parent_order_id,
  try_cast(security_id AS INT) AS security_id, nullif(trim(side), '') AS side,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.trade_orders
WHERE try_cast(order_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(order_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.trade_orders t USING stg_trade_orders s ON t.order_id = s.order_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_executions AS
SELECT
  try_cast(execution_id AS INT) AS execution_id, try_cast(order_id AS INT) AS order_id,
  nullif(trim(execution_reference), '') AS execution_reference,
  try_cast(executed_quantity AS DECIMAL(12,4)) AS executed_quantity,
  try_cast(execution_price AS DECIMAL(12,4)) AS execution_price,
  try_cast(executed_at AS TIMESTAMP) AS executed_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.executions
WHERE try_cast(execution_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(execution_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.executions t USING stg_executions s ON t.execution_id = s.execution_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_client_profiles AS
SELECT
  try_cast(client_id AS INT) AS client_id,
  try_cast(date_of_birth AS DATE) AS date_of_birth, nullif(trim(phone), '') AS phone,
  nullif(trim(tax_id_masked), '') AS tax_id_masked,
  nullif(trim(kyc_status), '') AS kyc_status,
  nullif(trim(risk_tolerance), '') AS risk_tolerance,
  nullif(trim(investment_objective), '') AS investment_objective,
  nullif(trim(annual_income_band), '') AS annual_income_band,
  try_cast(client_since AS DATE) AS client_since, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.client_profiles
WHERE try_cast(client_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(client_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.client_profiles t USING stg_client_profiles s ON t.client_id = s.client_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_client_addresses AS
SELECT
  try_cast(address_id AS INT) AS address_id, try_cast(client_id AS INT) AS client_id,
  nullif(trim(address_type), '') AS address_type, nullif(trim(line1), '') AS line1,
  nullif(trim(line2), '') AS line2, nullif(trim(city), '') AS city,
  nullif(trim(state), '') AS state, nullif(trim(postal_code), '') AS postal_code,
  nullif(trim(country_code), '') AS country_code,
  try_cast(is_primary AS BOOLEAN) AS is_primary, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.client_addresses
WHERE try_cast(address_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(address_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.client_addresses t USING stg_client_addresses s ON t.address_id = s.address_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_advisors AS
SELECT
  try_cast(advisor_id AS INT) AS advisor_id,
  nullif(trim(first_name), '') AS first_name, nullif(trim(last_name), '') AS last_name,
  nullif(trim(region), '') AS region,
  nullif(trim(license_number), '') AS license_number,
  try_cast(hire_date AS DATE) AS hire_date, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.advisors
WHERE try_cast(advisor_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(advisor_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.advisors t USING stg_advisors s ON t.advisor_id = s.advisor_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_account_advisors AS
SELECT
  try_cast(account_advisor_id AS INT) AS account_advisor_id,
  try_cast(account_id AS INT) AS account_id, try_cast(advisor_id AS INT) AS advisor_id,
  try_cast(start_date AS DATE) AS start_date, try_cast(end_date AS DATE) AS end_date,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.account_advisors
WHERE try_cast(account_advisor_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(account_advisor_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.account_advisors t USING stg_account_advisors s ON t.account_advisor_id = s.account_advisor_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_account_details AS
SELECT
  try_cast(account_id AS INT) AS account_id,
  nullif(trim(account_type), '') AS account_type,
  try_cast(opened_date AS DATE) AS opened_date,
  nullif(trim(account_status), '') AS account_status,
  try_cast(margin_enabled AS BOOLEAN) AS margin_enabled,
  nullif(trim(tax_treatment), '') AS tax_treatment, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.account_details
WHERE try_cast(account_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(account_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.account_details t USING stg_account_details s ON t.account_id = s.account_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_security_details AS
SELECT
  try_cast(security_id AS INT) AS security_id, nullif(trim(sector), '') AS sector,
  nullif(trim(exchange_code), '') AS exchange_code,
  nullif(trim(currency_code), '') AS currency_code,
  try_cast(listing_date AS DATE) AS listing_date,
  try_cast(expense_ratio_percent AS DECIMAL(5,2)) AS expense_ratio_percent,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.security_details
WHERE try_cast(security_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(security_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.security_details t USING stg_security_details s ON t.security_id = s.security_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_daily_prices AS
SELECT
  try_cast(price_id AS INT) AS price_id, try_cast(security_id AS INT) AS security_id,
  try_cast(price_date AS DATE) AS price_date,
  try_cast(open_price AS DECIMAL(12,4)) AS open_price,
  try_cast(high_price AS DECIMAL(12,4)) AS high_price,
  try_cast(low_price AS DECIMAL(12,4)) AS low_price,
  try_cast(close_price AS DECIMAL(12,4)) AS close_price,
  try_cast(volume AS INT) AS volume, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.daily_prices
WHERE try_cast(price_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(price_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.daily_prices t USING stg_daily_prices s ON t.price_id = s.price_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_commissions AS
SELECT
  try_cast(commission_id AS INT) AS commission_id,
  try_cast(execution_id AS INT) AS execution_id,
  try_cast(commission_amount AS DECIMAL(10,2)) AS commission_amount,
  try_cast(regulatory_fee AS DECIMAL(10,2)) AS regulatory_fee, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.commissions
WHERE try_cast(commission_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(commission_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.commissions t USING stg_commissions s ON t.commission_id = s.commission_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_positions AS
SELECT
  try_cast(position_id AS INT) AS position_id,
  try_cast(account_id AS INT) AS account_id,
  try_cast(security_id AS INT) AS security_id,
  try_cast(as_of_date AS DATE) AS as_of_date,
  try_cast(quantity AS DECIMAL(14,4)) AS quantity,
  try_cast(average_cost AS DECIMAL(12,4)) AS average_cost,
  try_cast(market_value AS DECIMAL(14,2)) AS market_value, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.positions
WHERE try_cast(position_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(position_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.positions t USING stg_positions s ON t.position_id = s.position_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_dividends AS
SELECT
  try_cast(dividend_id AS INT) AS dividend_id,
  try_cast(security_id AS INT) AS security_id, try_cast(ex_date AS DATE) AS ex_date,
  try_cast(pay_date AS DATE) AS pay_date,
  try_cast(amount_per_share AS DECIMAL(10,4)) AS amount_per_share,
  op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.dividends
WHERE try_cast(dividend_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(dividend_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.dividends t USING stg_dividends s ON t.dividend_id = s.dividend_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_cash_transactions AS
SELECT
  try_cast(cash_transaction_id AS INT) AS cash_transaction_id,
  try_cast(account_id AS INT) AS account_id,
  try_cast(transaction_date AS DATE) AS transaction_date,
  nullif(trim(transaction_type), '') AS transaction_type,
  try_cast(amount AS DECIMAL(14,2)) AS amount,
  nullif(trim(description), '') AS description,
  try_cast(security_id AS INT) AS security_id, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.cash_transactions
WHERE try_cast(cash_transaction_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(cash_transaction_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.cash_transactions t USING stg_cash_transactions s ON t.cash_transaction_id = s.cash_transaction_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_account_beneficiaries AS
SELECT
  try_cast(beneficiary_id AS INT) AS beneficiary_id,
  try_cast(account_id AS INT) AS account_id, nullif(trim(full_name), '') AS full_name,
  nullif(trim(relationship), '') AS relationship,
  try_cast(share_percent AS DECIMAL(5,2)) AS share_percent, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.account_beneficiaries
WHERE try_cast(beneficiary_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(beneficiary_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.account_beneficiaries t USING stg_account_beneficiaries s ON t.beneficiary_id = s.beneficiary_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

CREATE OR REPLACE TEMP VIEW stg_trade_order_status_history AS
SELECT
  try_cast(status_history_id AS INT) AS status_history_id,
  try_cast(order_id AS INT) AS order_id, nullif(trim(from_status), '') AS from_status,
  nullif(trim(to_status), '') AS to_status,
  try_cast(changed_at AS TIMESTAMP) AS changed_at, op = 'D' AS is_deleted,
  try_cast(source_updated_at AS TIMESTAMP) AS source_updated_at, source_system,
  source_batch_id, current_timestamp() AS silver_updated_at
FROM ridgeline_securities.bronze.trade_order_status_history
WHERE try_cast(status_history_id AS INT) IS NOT NULL
QUALIFY row_number() OVER (PARTITION BY try_cast(status_history_id AS INT)
  ORDER BY try_cast(source_updated_at AS TIMESTAMP) DESC, bronze_ingested_at DESC) = 1;
MERGE INTO ridgeline_securities.silver.trade_order_status_history t USING stg_trade_order_status_history s ON t.status_history_id = s.status_history_id
WHEN MATCHED AND s.source_updated_at > t.source_updated_at THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
