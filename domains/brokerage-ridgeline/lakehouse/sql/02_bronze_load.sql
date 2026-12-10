-- Ridgeline Securities: load the landing files into Bronze.
-- Upload the csv/, json/ and parquet/ folders to /Volumes/ridgeline_securities/landing/source_data/
-- (or change the path prefix below to your landing location).
--
-- Tables are deliberately routed through different formats so you practise all three.
-- Every table exists in every format: swap the folder and FILEFORMAT to change it.
-- Columns are cast to STRING explicitly, so typed Parquet/JSON values land safely.
-- COPY INTO skips files it has already loaded ('force'='false'), so reruns are safe.

COPY INTO ridgeline_securities.bronze.clients
FROM (
  SELECT
    CAST(client_id AS STRING) client_id, CAST(client_name AS STRING) client_name,
    CAST(client_reference AS STRING) client_reference, CAST(email AS STRING) email, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/csv/clients'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.securities
FROM (
  SELECT
    CAST(security_id AS STRING) security_id,
    CAST(security_name AS STRING) security_name, CAST(symbol AS STRING) symbol,
    CAST(asset_class AS STRING) asset_class, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/json/securities'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.brokerage_accounts
FROM (
  SELECT
    CAST(account_id AS STRING) account_id, CAST(account_name AS STRING) account_name,
    CAST(account_number AS STRING) account_number, CAST(region AS STRING) region,
    CAST(client_id AS STRING) client_id, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/parquet/brokerage_accounts'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.trade_orders
FROM (
  SELECT
    CAST(order_id AS STRING) order_id, CAST(account_id AS STRING) account_id,
    CAST(order_reference AS STRING) order_reference,
    CAST(routing_category AS STRING) routing_category,
    CAST(workflow_status AS STRING) workflow_status,
    CAST(estimated_value AS STRING) estimated_value,
    CAST(requested_quantity AS STRING) requested_quantity,
    CAST(order_date AS STRING) order_date, CAST(submitted_at AS STRING) submitted_at,
    CAST(recorded_at AS STRING) recorded_at, CAST(note AS STRING) note,
    CAST(backup_note AS STRING) backup_note,
    CAST(parent_order_id AS STRING) parent_order_id,
    CAST(security_id AS STRING) security_id, CAST(side AS STRING) side, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/csv/trade_orders'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.executions
FROM (
  SELECT
    CAST(execution_id AS STRING) execution_id, CAST(order_id AS STRING) order_id,
    CAST(execution_reference AS STRING) execution_reference,
    CAST(executed_quantity AS STRING) executed_quantity,
    CAST(execution_price AS STRING) execution_price,
    CAST(executed_at AS STRING) executed_at, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/json/executions'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.client_profiles
FROM (
  SELECT
    CAST(client_id AS STRING) client_id, CAST(date_of_birth AS STRING) date_of_birth,
    CAST(phone AS STRING) phone, CAST(tax_id_masked AS STRING) tax_id_masked,
    CAST(kyc_status AS STRING) kyc_status,
    CAST(risk_tolerance AS STRING) risk_tolerance,
    CAST(investment_objective AS STRING) investment_objective,
    CAST(annual_income_band AS STRING) annual_income_band,
    CAST(client_since AS STRING) client_since, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/parquet/client_profiles'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.client_addresses
FROM (
  SELECT
    CAST(address_id AS STRING) address_id, CAST(client_id AS STRING) client_id,
    CAST(address_type AS STRING) address_type, CAST(line1 AS STRING) line1,
    CAST(line2 AS STRING) line2, CAST(city AS STRING) city,
    CAST(state AS STRING) state, CAST(postal_code AS STRING) postal_code,
    CAST(country_code AS STRING) country_code, CAST(is_primary AS STRING) is_primary,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/csv/client_addresses'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.advisors
FROM (
  SELECT
    CAST(advisor_id AS STRING) advisor_id, CAST(first_name AS STRING) first_name,
    CAST(last_name AS STRING) last_name, CAST(region AS STRING) region,
    CAST(license_number AS STRING) license_number, CAST(hire_date AS STRING) hire_date,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/json/advisors'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.account_advisors
FROM (
  SELECT
    CAST(account_advisor_id AS STRING) account_advisor_id,
    CAST(account_id AS STRING) account_id, CAST(advisor_id AS STRING) advisor_id,
    CAST(start_date AS STRING) start_date, CAST(end_date AS STRING) end_date, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/parquet/account_advisors'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.account_details
FROM (
  SELECT
    CAST(account_id AS STRING) account_id, CAST(account_type AS STRING) account_type,
    CAST(opened_date AS STRING) opened_date,
    CAST(account_status AS STRING) account_status,
    CAST(margin_enabled AS STRING) margin_enabled,
    CAST(tax_treatment AS STRING) tax_treatment, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/csv/account_details'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.security_details
FROM (
  SELECT
    CAST(security_id AS STRING) security_id, CAST(sector AS STRING) sector,
    CAST(exchange_code AS STRING) exchange_code,
    CAST(currency_code AS STRING) currency_code,
    CAST(listing_date AS STRING) listing_date,
    CAST(expense_ratio_percent AS STRING) expense_ratio_percent, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/json/security_details'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.daily_prices
FROM (
  SELECT
    CAST(price_id AS STRING) price_id, CAST(security_id AS STRING) security_id,
    CAST(price_date AS STRING) price_date, CAST(open_price AS STRING) open_price,
    CAST(high_price AS STRING) high_price, CAST(low_price AS STRING) low_price,
    CAST(close_price AS STRING) close_price, CAST(volume AS STRING) volume, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/parquet/daily_prices'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.commissions
FROM (
  SELECT
    CAST(commission_id AS STRING) commission_id,
    CAST(execution_id AS STRING) execution_id,
    CAST(commission_amount AS STRING) commission_amount,
    CAST(regulatory_fee AS STRING) regulatory_fee, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/csv/commissions'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.positions
FROM (
  SELECT
    CAST(position_id AS STRING) position_id, CAST(account_id AS STRING) account_id,
    CAST(security_id AS STRING) security_id, CAST(as_of_date AS STRING) as_of_date,
    CAST(quantity AS STRING) quantity, CAST(average_cost AS STRING) average_cost,
    CAST(market_value AS STRING) market_value, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/json/positions'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.dividends
FROM (
  SELECT
    CAST(dividend_id AS STRING) dividend_id, CAST(security_id AS STRING) security_id,
    CAST(ex_date AS STRING) ex_date, CAST(pay_date AS STRING) pay_date,
    CAST(amount_per_share AS STRING) amount_per_share, op, source_updated_at,
    source_system, source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/parquet/dividends'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.cash_transactions
FROM (
  SELECT
    CAST(cash_transaction_id AS STRING) cash_transaction_id,
    CAST(account_id AS STRING) account_id,
    CAST(transaction_date AS STRING) transaction_date,
    CAST(transaction_type AS STRING) transaction_type, CAST(amount AS STRING) amount,
    CAST(description AS STRING) description, CAST(security_id AS STRING) security_id,
    op, source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/csv/cash_transactions'
)
FILEFORMAT = CSV FORMAT_OPTIONS ('header'='true') COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.account_beneficiaries
FROM (
  SELECT
    CAST(beneficiary_id AS STRING) beneficiary_id,
    CAST(account_id AS STRING) account_id, CAST(full_name AS STRING) full_name,
    CAST(relationship AS STRING) relationship,
    CAST(share_percent AS STRING) share_percent, op, source_updated_at, source_system,
    source_batch_id, current_timestamp() bronze_ingested_at,
    _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/json/account_beneficiaries'
)
FILEFORMAT = JSON COPY_OPTIONS ('force'='false');

COPY INTO ridgeline_securities.bronze.trade_order_status_history
FROM (
  SELECT
    CAST(status_history_id AS STRING) status_history_id,
    CAST(order_id AS STRING) order_id, CAST(from_status AS STRING) from_status,
    CAST(to_status AS STRING) to_status, CAST(changed_at AS STRING) changed_at, op,
    source_updated_at, source_system, source_batch_id,
    current_timestamp() bronze_ingested_at, _metadata.file_path source_file
  FROM '/Volumes/ridgeline_securities/landing/source_data/parquet/trade_order_status_history'
)
FILEFORMAT = PARQUET COPY_OPTIONS ('force'='false');

-- Row counts after the initial load.
SELECT 'clients' table_name, count(*) row_count FROM ridgeline_securities.bronze.clients
UNION ALL
SELECT 'securities' table_name, count(*) row_count FROM ridgeline_securities.bronze.securities
UNION ALL
SELECT 'brokerage_accounts' table_name, count(*) row_count FROM ridgeline_securities.bronze.brokerage_accounts
UNION ALL
SELECT 'trade_orders' table_name, count(*) row_count FROM ridgeline_securities.bronze.trade_orders
UNION ALL
SELECT 'executions' table_name, count(*) row_count FROM ridgeline_securities.bronze.executions
UNION ALL
SELECT 'client_profiles' table_name, count(*) row_count FROM ridgeline_securities.bronze.client_profiles
UNION ALL
SELECT 'client_addresses' table_name, count(*) row_count FROM ridgeline_securities.bronze.client_addresses
UNION ALL
SELECT 'advisors' table_name, count(*) row_count FROM ridgeline_securities.bronze.advisors
UNION ALL
SELECT 'account_advisors' table_name, count(*) row_count FROM ridgeline_securities.bronze.account_advisors
UNION ALL
SELECT 'account_details' table_name, count(*) row_count FROM ridgeline_securities.bronze.account_details
UNION ALL
SELECT 'security_details' table_name, count(*) row_count FROM ridgeline_securities.bronze.security_details
UNION ALL
SELECT 'daily_prices' table_name, count(*) row_count FROM ridgeline_securities.bronze.daily_prices
UNION ALL
SELECT 'commissions' table_name, count(*) row_count FROM ridgeline_securities.bronze.commissions
UNION ALL
SELECT 'positions' table_name, count(*) row_count FROM ridgeline_securities.bronze.positions
UNION ALL
SELECT 'dividends' table_name, count(*) row_count FROM ridgeline_securities.bronze.dividends
UNION ALL
SELECT 'cash_transactions' table_name, count(*) row_count FROM ridgeline_securities.bronze.cash_transactions
UNION ALL
SELECT 'account_beneficiaries' table_name, count(*) row_count FROM ridgeline_securities.bronze.account_beneficiaries
UNION ALL
SELECT 'trade_order_status_history' table_name, count(*) row_count FROM ridgeline_securities.bronze.trade_order_status_history;
