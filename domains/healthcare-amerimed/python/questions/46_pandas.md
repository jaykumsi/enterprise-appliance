# 46 · pandas (Series and DataFrames)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/pandas](https://github.com/tinitiateprime/python/tree/main/python-libraries/pandas)

Subtopics (Series and DataFrame versions of each): creation, head/tail, indexing and slicing (boolean indexing), detecting missing values (isna/isnull), removing, filling and interpolating missing values, grouping, merging, pivoting, reshaping, date ranges, to_datetime, Timestamp/DatetimeIndex, resampling, rolling windows, shifting and time-zone handling. Install: `pip install pandas`.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install pandas`

## Beginner

### PD-B01 · Series creation

Create a Series of systolic readings from VITALS indexed by patient id (`pd.Series(values, index=ids, name="systolic")`). Print it and its dtype.

### PD-B02 · DataFrame creation

Create DataFrames from PATIENTS, ENCOUNTERS and CLAIMS with `pd.DataFrame(list_of_dicts)`. Print each shape and the PATIENTS columns.

### PD-B03 · head and tail

Show the first 3 and last 2 encounters with `head(3)` / `tail(2)` (columns encounter_id, date, type only).

### PD-B04 · Selecting columns

Select one column (Series) and two columns (DataFrame) from the PATIENTS frame, and print their types.

### PD-B05 · Boolean indexing

Filter encounters with charge above 1000 and print id and charge.

### PD-B06 · loc and iloc

Set `encounter_id` as the index. Use `.loc[1004]` to get one row by label and `.iloc[0:2]` to get the first two rows by position.

### PD-B07 · Detecting missing values

Use `isna()` (and its alias `isnull()`) to count missing values per column in the PATIENTS and ENCOUNTERS frames.

### PD-B08 · Removing missing values

Drop encounters whose charge is missing with `dropna(subset=["charge"])`. Print the number of rows before and after.

### PD-B09 · Filling missing values

Fill missing emails with `"(none)"` and missing heart rates in VITALS with the column mean (rounded).

### PD-B10 · Basic statistics

Print `describe()` for the charge column and the mean/min/max of systolic in VITALS.

### PD-B11 · Sorting

Sort claims by billed descending and show claim_id, payer, billed.

### PD-B12 · Adding columns

Add a `balance = billed - paid` column and a `collection_rate` column (paid / billed, 2 decimals) to the claims frame.

### PD-B13 · value_counts

Count encounters per type and patients per insurance with `value_counts()`.

### PD-B14 · to_datetime

Convert the encounter `date` column to datetime with `pd.to_datetime` and print the dtype and the month of each encounter.

### PD-B15 · Reading and writing CSV

Write the claims frame to `claims.csv` with `to_csv(index=False)` and read it back with `pd.read_csv`. Check the shapes match.

## Intermediate

### PD-I01 · Grouping

Group encounters by type and compute count, total and mean charge (`groupby().agg`).

### PD-I02 · Grouping multiple keys

Group claims by payer and status and sum billed and paid; reset the index to get a flat table.

### PD-I03 · Merging

Merge encounters with patients (on patient_id) and providers (on provider_id) to list encounter_id, patient name and provider name.

### PD-I04 · Join types

Left-join encounters to claims (some encounters have no claim) and count encounters without a claim. Compare with an inner join's row count. Use
`indicator=True`.

### PD-I05 · Pivoting

Pivot encounters into a table with patient_id rows, type columns and total charge values (`pivot_table`, fill 0).

### PD-I06 · Reshaping (melt)

Reshape VITALS from wide (systolic, diastolic, heart_rate columns) to long format with `melt` (patient_id, date, measure, value), then back with
`pivot`.

### PD-I07 · Date ranges

Create a daily `pd.date_range` for Q1 2024 and count encounters per day, filling days without encounters with 0 (`reindex`). Print the number of
days and of busy days.

### PD-I08 · DatetimeIndex

Set the encounter date as a DatetimeIndex and select February 2024 with partial string indexing (`df.loc["2024-02"]`).

### PD-I09 · Resampling

Resample encounter charges to monthly totals (`resample("MS").sum()`) and weekly counts.

### PD-I10 · Rolling windows

Sort VITALS by date and compute a 3-reading rolling mean of systolic pressure with `rolling(3).mean()` (the first two values are NaN because
the window isn't full yet).

### PD-I11 · Shifting

Use `shift(1)` to compute the change in systolic between consecutive readings of the same patient (`groupby("patient_id")["systolic"].diff()` vs
shift).

### PD-I12 · Interpolating missing values

Create a Series of daily heart rates for one week with two missing days (NaN) and fill them with `interpolate()` (linear) and with `ffill()`;
compare.

### PD-I13 · Time zones

Localize encounter timestamps (noon local) to America/Chicago with `tz_localize`, convert to UTC and New York with `tz_convert`.

### PD-I14 · apply and map

Use `map` with a dict to add the provider specialty to encounters, and `apply` with a function to label each claim as full/partial/none payment.

### PD-I15 · String methods

Use the `.str` accessor to split patient names into first/last columns, upper-case last names and find emails ending with `example.com`.

## Advanced

### PD-A01 · Patient 360 frame

Build one tidy frame per encounter with patient name, age at visit, provider specialty, charge, claim status (or "No claim"), paid, and number of
diagnosis codes; then compute per-specialty totals.

### PD-A02 · Readmissions with shift

Find 30-day revisits with pandas: sort encounters by patient and date, use `groupby().shift(-1)` to get each patient's next visit date and type, and
flag rows where the next visit is within 30 days after an Inpatient/Emergency encounter. (The sample data has none within 30 days; also show
the result for a 90-day window.)

### PD-A03 · Time series features

Generate a synthetic daily ER arrivals series for 90 days (seeded random Poisson with a weekly pattern), then compute 7-day rolling mean, week-over-week
change (`shift(7)`), the busiest weekday on average and resample to weekly totals.

### PD-A04 · Data cleaning pipeline

Clean the messy INTAKE_LINES with pandas in a method chain: split into columns, strip whitespace, title-case names, upper-case states, parse dates
with `errors="coerce"`, drop invalid rows and report what was dropped.

### PD-A05 · Window functions

Rank claims by billed within each payer (`groupby().rank`), compute each claim's share of the payer total (`transform("sum")`) and a running total
per payer in claim order (`cumsum`).

### PD-A06 · MultiIndex

Create a MultiIndex series of total charge by (month, type), select one month with `.loc`, swap levels and unstack into a table.

### PD-A07 · Merging time series (asof)

Attach to each encounter the most recent vitals reading on or before the encounter date for the same patient using `pd.merge_asof` (by patient_id).

### PD-A08 · Resampling with irregular data

Given irregular vitals timestamps for one patient (several per day, gaps), resample to hourly means with `resample("h").mean()`, interpolate gaps with
`limit=2`, and show which hours stayed NaN.

### PD-A09 · Performance: vectorization

Compute a copay column for 200,000 synthetic encounters three ways: Python loop over rows (`iterrows` on a 2,000-row sample, scaled), `apply`, and
vectorized `np.where`/arithmetic. Verify results match and print whether vectorized was fastest.

### PD-A10 · Categoricals and memory

Generate 500,000 claim rows with repeated payer/status strings and compare memory usage before/after converting them to `category` dtype
(`memory_usage(deep=True)`).

### PD-A11 · Cohort analysis

Build a simple cohort table: patients grouped by the month of their first encounter (cohort) vs months since first visit; values = number of patients
with a visit. Use `groupby` + `transform("min")` + period arithmetic.

### PD-A12 · Wide report export

Produce a provider x month revenue report with row and column totals (`pivot_table(margins=True)`), formatted as currency strings, and export it to
CSV and to an HTML table.

### PD-A13 · Validation with pandas

Validate the claims frame with vectorized checks: claim id pattern, payer in allowed set, paid <= billed, no duplicate ids. Build a "problems" frame
(row index, column, problem) by concatenating the failing masks. Add two bad rows first.

### PD-A14 · Time zone aware aggregation

Encounters happen at different sites (timezones from the patient's state). Store event timestamps in UTC, then compute daily counts by LOCAL date per
site using `tz_convert` before grouping. Show a case where UTC date and local date differ.

### PD-A15 · Chunked processing

Process a large CSV (300,000 generated claim rows) with `pd.read_csv(..., chunksize=50_000)`, aggregating billed per status across chunks, and confirm
it matches reading the file whole.

## Expert

Expert questions are job-ready challenges: each one combines several ideas, has traps in the data and ends with **acceptance checks**. Paste the checks under your answer and run it: if every `assert` passes, your answer is correct.

### PD-E01 · Merging (validated joins, orphans and anti-joins)

Build one analysis table `encounters + patients + providers + claims` with `pd.merge`, using `validate=` so a bad key
relationship raises (`"many_to_one"` for patients/providers, `"one_to_one"` for claims) and `indicator=True` to find
encounters with no claim. Then: an **anti-join** listing patients with no encounters, a check that inserting a duplicate
patient row makes the merge raise `pandas.errors.MergeError`, and the unbilled amount (charges with no claim).

Acceptance checks:

```python
import pandas as pd
t, unbilled_ids, never_seen, unbilled_amount = build_table()
assert len(t) == 10 and list(unbilled_ids) == [1008, 1010] and list(never_seen) == [108]
assert unbilled_amount == 210.0
assert t.loc[t.encounter_id == 1003, ["name", "provider_name", "status_claim"]].values.tolist() == [["Aisha Khan", "Dr. Laura Kim", "Denied"]]
try:
    build_table(extra_patient=True); raise AssertionError
except pd.errors.MergeError:
    pass
```

### PD-E02 · Grouping (window functions: shift, diff, rank and cumulative sums)

Using `groupby(...).transform/shift/cumsum/rank` (no Python loops), add these columns to ENCOUNTERS sorted by patient
and date: `visit_no` (1, 2, ... per patient), `days_since_prev` (NaN for the first visit), `readmit_30` (True when the
previous visit was within 30 days), `running_charge` per patient (missing charge counts as 0), and `charge_rank_in_type`
(dense rank of charge within each encounter type, highest = 1, missing charge ranked last).

Acceptance checks:

```python
df = window_columns()
r101 = df[df.patient_id == 101]
assert r101["visit_no"].tolist() == [1, 2] and r101["days_since_prev"].tolist()[1] == 28.0 and r101["readmit_30"].tolist() == [False, True]
assert r101["running_charge"].tolist() == [180.0, 500.0]
assert df.set_index("encounter_id").loc[1005, "charge_rank_in_type"] == 1
assert df.set_index("encounter_id").loc[1010, "charge_rank_in_type"] == 5
assert int(df["readmit_30"].sum()) == 1
```

### PD-E03 · Reshaping (pivot_table with margins, melt and MultiIndex)

Produce a provider x month revenue report with `pivot_table`: rows = provider name, columns = month (`2024-01` ..
`2024-03`), values = charge summed, missing cells 0, with an `All` row and column (`margins=True`). Then reverse it with
`melt`/`stack` back to long format (excluding the margins) and prove the long table sums to the same total. Finally
build a two-level column index (`type`, `status`) count table with `pd.crosstab`.

Acceptance checks:

```python
wide, long, ct = reports()
assert wide.loc["All", "All"] == 19490.5 and wide.loc["Dr. Priya Nair", "2024-02"] == 320.0
assert list(wide.columns) == ["2024-01", "2024-02", "2024-03", "All"]
assert long["charge"].sum() == 19490.5 and len(long) == 12
assert ct.loc["Dr. Thomas Reed", ("Outpatient", "Open")] == 2
```

### PD-E04 · Time series (resampling, gaps and rolling windows)

Turn ENCOUNTERS into a **weekly** revenue series (weeks starting Monday) from the first to the last encounter week,
filling weeks with no encounters with 0 (`resample("W-MON", label="left", closed="left")`), then add a 4-week rolling
mean (`min_periods=1`), a cumulative total and the week-over-week change. Also compute the busiest weekday by encounter
count with `dt.day_name()` (Friday and Monday tie with 3 each: break ties alphabetically).

Acceptance checks:

```python
import pandas as pd
w, busiest = weekly()
assert w.index[0] == pd.Timestamp("2024-01-01") and w.index.freqstr == "W-MON" and len(w) == 13
assert w.loc["2024-01-08", "revenue"] == 5400.0 and w.loc["2024-01-22", "revenue"] == 0.0
assert w["cumulative"].iloc[-1] == 19490.5
assert busiest == "Friday"
```

### PD-E05 · Performance (vectorisation, categoricals and memory)

Generate 200,000 synthetic claims (`numpy.random.default_rng(0)`: payer from the 4 payers, billed uniform 50-9,000,
paid = billed x rate where rate depends on payer, status Paid/Denied/Pending with probabilities 0.8/0.1/0.1). Compute a
`tier` column (`"high"` if billed > 5,000, `"mid"` if > 1,000, else `"low"`) and `patient_share` two ways:
`DataFrame.apply(axis=1)` and vectorised `numpy.select` / arithmetic. Prove they match, the vectorised version is at least
20x faster, and converting `payer`, `status` and `tier` to `category` cuts memory use by more than half.

Acceptance checks:

```python
r = perf_demo(200_000)
assert r["same"] and r["speedup"] > 20 and r["mem_after"] < r["mem_before"] / 2
assert r["tiers"] == {"high": r["tiers"]["high"], "mid": r["tiers"]["mid"], "low": r["tiers"]["low"]}
assert sum(r["tiers"].values()) == 200_000
```
