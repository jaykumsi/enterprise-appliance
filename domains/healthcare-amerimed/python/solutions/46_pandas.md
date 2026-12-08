# 46 · pandas (Series and DataFrames) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/46_pandas.md) · Source: [46_pandas.py](46_pandas.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Beginner

### PD-B01 · Series creation

Create a Series of systolic readings from VITALS indexed by patient id (`pd.Series(values, index=ids, name="systolic")`). Print it and its dtype.

```python
import pandas as pd
from amerimed import VITALS
s = pd.Series([v["systolic"] for v in VITALS], index=[v["patient_id"] for v in VITALS], name="systolic")
print(s.head(3), s.dtype, sep="\n")
```

Output:

```text
101    128
102    152
103    118
Name: systolic, dtype: int64
int64
```

### PD-B02 · DataFrame creation

Create DataFrames from PATIENTS, ENCOUNTERS and CLAIMS with `pd.DataFrame(list_of_dicts)`. Print each shape and the PATIENTS columns.

```python
import pandas as pd
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS
patients, enc, claims = pd.DataFrame(PATIENTS), pd.DataFrame(ENCOUNTERS), pd.DataFrame(CLAIMS)
print(patients.shape, enc.shape, claims.shape)
print(list(patients.columns))
```

Output:

```text
(8, 9) (10, 7) (8, 6)
['patient_id', 'name', 'dob', 'gender', 'state', 'region', 'insurance', 'phone', 'email']
```

### PD-B03 · head and tail

Show the first 3 and last 2 encounters with `head(3)` / `tail(2)` (columns encounter_id, date, type only).

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS)[["encounter_id", "date", "type"]]
print(df.head(3).to_string(index=False))
print(df.tail(2).to_string(index=False))
```

Output:

```text
 encounter_id       date       type
         1001 2024-01-05 Outpatient
         1002 2024-01-09  Inpatient
         1003 2024-01-15  Emergency
 encounter_id       date       type
         1009 2024-03-18  Emergency
         1010 2024-03-25 Outpatient
```

### PD-B04 · Selecting columns

Select one column (Series) and two columns (DataFrame) from the PATIENTS frame, and print their types.

```python
import pandas as pd
from amerimed import PATIENTS
df = pd.DataFrame(PATIENTS)
print(type(df["name"]).__name__, type(df[["name", "state"]]).__name__)
print(df[["name", "state"]].head(2).to_string(index=False))
```

Output:

```text
Series DataFrame
        name state
 Maria Lopez    TX
James Carter    NY
```

### PD-B05 · Boolean indexing

Filter encounters with charge above 1000 and print id and charge.

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS)
print(df.loc[df["charge"] > 1000, ["encounter_id", "charge"]].to_string(index=False))
```

Output:

```text
 encounter_id  charge
         1002  5400.0
         1003  1250.5
         1005  8900.0
         1007  2100.0
```

### PD-B06 · loc and iloc

Set `encounter_id` as the index. Use `.loc[1004]` to get one row by label and `.iloc[0:2]` to get the first two rows by position.

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS).set_index("encounter_id")
print(df.loc[1004, ["date", "type", "charge"]].to_dict())
print(df.iloc[0:2][["date", "type"]].to_string())
```

Output:

```text
{'date': '2024-02-02', 'type': 'Outpatient', 'charge': 320.0}
                    date        type
encounter_id                        
1001          2024-01-05  Outpatient
1002          2024-01-09   Inpatient
```

### PD-B07 · Detecting missing values

Use `isna()` (and its alias `isnull()`) to count missing values per column in the PATIENTS and ENCOUNTERS frames.

```python
import pandas as pd
from amerimed import ENCOUNTERS, PATIENTS
p, e = pd.DataFrame(PATIENTS), pd.DataFrame(ENCOUNTERS)
print(p.isna().sum()[lambda s: s > 0].to_dict(), e.isnull().sum()[lambda s: s > 0].to_dict())
```

Output:

```text
{'phone': 1, 'email': 1} {'charge': 1}
```

### PD-B08 · Removing missing values

Drop encounters whose charge is missing with `dropna(subset=["charge"])`. Print the number of rows before and after.

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS)
print(len(df), len(df.dropna(subset=["charge"])))
```

Output:

```text
10 9
```

### PD-B09 · Filling missing values

Fill missing emails with `"(none)"` and missing heart rates in VITALS with the column mean (rounded).

```python
import pandas as pd
from amerimed import PATIENTS, VITALS
p = pd.DataFrame(PATIENTS)
v = pd.DataFrame(VITALS)
p["email"] = p["email"].fillna("(none)")
v["heart_rate"] = v["heart_rate"].fillna(round(v["heart_rate"].mean()))
print(p.loc[p["patient_id"] == 104, "email"].item(), v.loc[v["patient_id"] == 105, "heart_rate"].item())
```

Output:

```text
(none) 82.0
```

### PD-B10 · Basic statistics

Print `describe()` for the charge column and the mean/min/max of systolic in VITALS.

```python
import pandas as pd
from amerimed import ENCOUNTERS, VITALS
print(pd.DataFrame(ENCOUNTERS)["charge"].describe().round(2).to_dict())
v = pd.DataFrame(VITALS)["systolic"]
print(round(v.mean(), 1), v.min(), v.max())
```

Output:

```text
{'count': 9.0, 'mean': 2165.61, 'std': 3026.89, 'min': 150.0, '25%': 210.0, '50%': 980.0, '75%': 2100.0, 'max': 8900.0}
133.9 110 165
```

### PD-B11 · Sorting

Sort claims by billed descending and show claim_id, payer, billed.

```python
import pandas as pd
from amerimed import CLAIMS
print(pd.DataFrame(CLAIMS).sort_values("billed", ascending=False)[["claim_id", "payer", "billed"]].head(4).to_string(index=False))
```

Output:

```text
claim_id    payer  billed
  C-5005 Medicaid  8900.0
  C-5002    Aetna  5400.0
  C-5007 Medicare  2100.0
  C-5003    Cigna  1250.5
```

### PD-B12 · Adding columns

Add a `balance = billed - paid` column and a `collection_rate` column (paid / billed, 2 decimals) to the claims frame.

```python
import pandas as pd
from amerimed import CLAIMS
df = pd.DataFrame(CLAIMS)
df["balance"] = df["billed"] - df["paid"]
df["collection_rate"] = (df["paid"] / df["billed"]).round(2)
print(df[["claim_id", "balance", "collection_rate"]].head(3).to_string(index=False))
```

Output:

```text
claim_id  balance  collection_rate
  C-5001     36.0              0.8
  C-5002    540.0              0.9
  C-5003   1250.5              0.0
```

### PD-B13 · value_counts

Count encounters per type and patients per insurance with `value_counts()`.

```python
import pandas as pd
from amerimed import ENCOUNTERS, PATIENTS
print(pd.DataFrame(ENCOUNTERS)["type"].value_counts().to_dict())
print(pd.DataFrame(PATIENTS)["insurance"].value_counts().to_dict())
```

Output:

```text
{'Outpatient': 5, 'Emergency': 3, 'Inpatient': 2}
{'Medicare': 2, 'Aetna': 2, 'Cigna': 2, 'Medicaid': 1, 'Self-Pay': 1}
```

### PD-B14 · to_datetime

Convert the encounter `date` column to datetime with `pd.to_datetime` and print the dtype and the month of each encounter.

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS)
df["date"] = pd.to_datetime(df["date"])
print(df["date"].dtype, df["date"].dt.month.tolist())
```

Output:

```text
datetime64[us] [1, 1, 1, 2, 2, 2, 3, 3, 3, 3]
```

### PD-B15 · Reading and writing CSV

Write the claims frame to `claims.csv` with `to_csv(index=False)` and read it back with `pd.read_csv`. Check the shapes match.

```python
import pandas as pd
from amerimed import CLAIMS
pd.DataFrame(CLAIMS).to_csv("claims.csv", index=False)
back = pd.read_csv("claims.csv")
print(back.shape == pd.DataFrame(CLAIMS).shape, back.dtypes["billed"])
```

Output:

```text
True float64
```

## Intermediate

### PD-I01 · Grouping

Group encounters by type and compute count, total and mean charge (`groupby().agg`).

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS)
print(df.groupby("type")["charge"].agg(["count", "sum", "mean"]).round(2).to_string())
```

Output:

```text
            count      sum    mean
type                              
Emergency       3   4330.5  1443.5
Inpatient       2  14300.0  7150.0
Outpatient      4    860.0   215.0
```

### PD-I02 · Grouping multiple keys

Group claims by payer and status and sum billed and paid; reset the index to get a flat table.

```python
import pandas as pd
from amerimed import CLAIMS
out = pd.DataFrame(CLAIMS).groupby(["payer", "status"], as_index=False)[["billed", "paid"]].sum()
print(out.to_string(index=False))
```

Output:

```text
   payer  status  billed   paid
   Aetna  Denied   980.0    0.0
   Aetna    Paid  5550.0 4980.0
   Cigna  Denied  1250.5    0.0
Medicaid Pending  8900.0    0.0
Medicare    Paid  2600.0 2080.0
```

### PD-I03 · Merging

Merge encounters with patients (on patient_id) and providers (on provider_id) to list encounter_id, patient name and provider name.

```python
import pandas as pd
from amerimed import ENCOUNTERS, PATIENTS, PROVIDERS
df = (pd.DataFrame(ENCOUNTERS)
      .merge(pd.DataFrame(PATIENTS)[["patient_id", "name"]], on="patient_id")
      .merge(pd.DataFrame(PROVIDERS)[["provider_id", "name"]], on="provider_id", suffixes=("_patient", "_provider")))
print(df[["encounter_id", "name_patient", "name_provider"]].head(4).to_string(index=False))
```

Output:

```text
 encounter_id name_patient   name_provider
         1001  Maria Lopez Dr. Thomas Reed
         1002 James Carter  Dr. Priya Nair
         1003   Aisha Khan   Dr. Laura Kim
         1004  Maria Lopez  Dr. Priya Nair
```

### PD-I04 · Join types

Left-join encounters to claims (some encounters have no claim) and count encounters without a claim. Compare with an inner join's row count. Use
`indicator=True`.

```python
import pandas as pd
from amerimed import CLAIMS, ENCOUNTERS
left = pd.DataFrame(ENCOUNTERS).merge(pd.DataFrame(CLAIMS), on="encounter_id", how="left", indicator=True)
inner = pd.DataFrame(ENCOUNTERS).merge(pd.DataFrame(CLAIMS), on="encounter_id", how="inner")
print(len(left), len(inner), left.loc[left["_merge"] == "left_only", "encounter_id"].tolist())
```

Output:

```text
10 8 [1008, 1010]
```

### PD-I05 · Pivoting

Pivot encounters into a table with patient_id rows, type columns and total charge values (`pivot_table`, fill 0).

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS)
print(df.pivot_table(index="patient_id", columns="type", values="charge", aggfunc="sum", fill_value=0).to_string())
```

Output:

```text
type        Emergency  Inpatient  Outpatient
patient_id                                  
101               0.0        0.0       500.0
102             980.0     5400.0         0.0
103            1250.5        0.0         0.0
104               0.0     8900.0         0.0
105               0.0        0.0       150.0
106            2100.0        0.0         0.0
107               0.0        0.0       210.0
```

### PD-I06 · Reshaping (melt)

Reshape VITALS from wide (systolic, diastolic, heart_rate columns) to long format with `melt` (patient_id, date, measure, value), then back with
`pivot`.

```python
import pandas as pd
from amerimed import VITALS
wide = pd.DataFrame(VITALS)[["patient_id", "date", "systolic", "diastolic", "heart_rate"]]
long = wide.melt(id_vars=["patient_id", "date"], var_name="measure", value_name="value")
print(long.head(3).to_string(index=False), len(long))
back = long.pivot(index=["patient_id", "date"], columns="measure", values="value").reset_index()
print(back.shape)
```

Output:

```text
 patient_id       date  measure  value
        101 2024-01-05 systolic  128.0
        102 2024-01-09 systolic  152.0
        103 2024-01-15 systolic  118.0 24
(8, 5)
```

### PD-I07 · Date ranges

Create a daily `pd.date_range` for Q1 2024 and count encounters per day, filling days without encounters with 0 (`reindex`). Print the number of
days and of busy days.

```python
import pandas as pd
from amerimed import ENCOUNTERS
days = pd.date_range("2024-01-01", "2024-03-31", freq="D")
counts = pd.to_datetime(pd.DataFrame(ENCOUNTERS)["date"]).value_counts().reindex(days, fill_value=0)
print(len(days), int((counts > 0).sum()), int(counts.sum()))
```

Output:

```text
91 10 10
```

### PD-I08 · DatetimeIndex

Set the encounter date as a DatetimeIndex and select February 2024 with partial string indexing (`df.loc["2024-02"]`).

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS)
df.index = pd.DatetimeIndex(pd.to_datetime(df.pop("date")))
print(df.sort_index().loc["2024-02", ["encounter_id", "type"]].to_string())
```

Output:

```text
            encounter_id        type
date                                
2024-02-02          1004  Outpatient
2024-02-11          1005   Inpatient
2024-02-20          1006  Outpatient
```

### PD-I09 · Resampling

Resample encounter charges to monthly totals (`resample("MS").sum()`) and weekly counts.

```python
import pandas as pd
from amerimed import ENCOUNTERS
s = pd.DataFrame(ENCOUNTERS).assign(date=lambda d: pd.to_datetime(d["date"])).set_index("date")["charge"]
print(s.resample("MS").sum().to_dict())
print(s.resample("W").count().loc[lambda x: x > 0].size)
```

Output:

```text
{Timestamp('2024-01-01 00:00:00'): 6830.5, Timestamp('2024-02-01 00:00:00'): 9370.0, Timestamp('2024-03-01 00:00:00'): 3290.0}
9
```

### PD-I10 · Rolling windows

Sort VITALS by date and compute a 3-reading rolling mean of systolic pressure with `rolling(3).mean()` (the first two values are NaN because
the window isn't full yet).

```python
import pandas as pd
from amerimed import VITALS
s = pd.DataFrame(VITALS).sort_values("date")["systolic"].reset_index(drop=True)
print(s.rolling(3).mean().round(1).tolist())
```

Output:

```text
[nan, nan, 132.7, 135.0, 131.3, 128.7, 138.7, 132.3]
```

### PD-I11 · Shifting

Use `shift(1)` to compute the change in systolic between consecutive readings of the same patient (`groupby("patient_id")["systolic"].diff()` vs
shift).

```python
import pandas as pd
from amerimed import VITALS
v = pd.DataFrame(VITALS).sort_values(["patient_id", "date"])
v["prev"] = v.groupby("patient_id")["systolic"].shift(1)
v["change"] = v["systolic"] - v["prev"]
print(v.dropna(subset=["prev"])[["patient_id", "date", "prev", "systolic", "change"]].to_string(index=False))
```

Output:

```text
 patient_id       date  prev  systolic  change
        101 2024-02-02 128.0       135     7.0
```

### PD-I12 · Interpolating missing values

Create a Series of daily heart rates for one week with two missing days (NaN) and fill them with `interpolate()` (linear) and with `ffill()`;
compare.

```python
import numpy as np
import pandas as pd
s = pd.Series([72, np.nan, 76, 80, np.nan, np.nan, 74], index=pd.date_range("2024-03-01", periods=7, freq="D"))
print(s.interpolate().round(1).tolist())
print(s.ffill().tolist())
```

Output:

```text
[72.0, 74.0, 76.0, 80.0, 78.0, 76.0, 74.0]
[72.0, 72.0, 76.0, 80.0, 80.0, 80.0, 74.0]
```

### PD-I13 · Time zones

Localize encounter timestamps (noon local) to America/Chicago with `tz_localize`, convert to UTC and New York with `tz_convert`.

```python
import pandas as pd
from amerimed import ENCOUNTERS
ts = pd.to_datetime(pd.DataFrame(ENCOUNTERS)["date"].head(3)) + pd.Timedelta(hours=12)
local = ts.dt.tz_localize("America/Chicago")
print(local.dt.tz_convert("UTC").dt.strftime("%Y-%m-%d %H:%M %Z").tolist())
print(local.dt.tz_convert("America/New_York").dt.hour.tolist())
```

Output:

```text
['2024-01-05 18:00 UTC', '2024-01-09 18:00 UTC', '2024-01-15 18:00 UTC']
[13, 13, 13]
```

### PD-I14 · apply and map

Use `map` with a dict to add the provider specialty to encounters, and `apply` with a function to label each claim as full/partial/none payment.

```python
import pandas as pd
from amerimed import CLAIMS, ENCOUNTERS, PROVIDERS
enc = pd.DataFrame(ENCOUNTERS)
enc["specialty"] = enc["provider_id"].map({p["provider_id"]: p["specialty"] for p in PROVIDERS})
claims = pd.DataFrame(CLAIMS)
claims["label"] = claims.apply(lambda r: "none" if r["paid"] == 0 else "full" if r["paid"] >= 0.9 * r["billed"] else "partial",
                               axis=1)
print(enc["specialty"].head(3).tolist(), claims["label"].tolist())
```

Output:

```text
['Family Medicine', 'Cardiology', 'Emergency'] ['partial', 'full', 'none', 'partial', 'none', 'partial', 'partial', 'none']
```

### PD-I15 · String methods

Use the `.str` accessor to split patient names into first/last columns, upper-case last names and find emails ending with `example.com`.

```python
import pandas as pd
from amerimed import PATIENTS
p = pd.DataFrame(PATIENTS)
p[["first", "last"]] = p["name"].str.split(" ", n=1, expand=True)
p["last"] = p["last"].str.upper()
print(p[["first", "last"]].head(3).to_string(index=False), p["email"].str.endswith("example.com", na=False).sum())
```

Output:

```text
first   last
Maria  LOPEZ
James CARTER
Aisha   KHAN 7
```

## Advanced

### PD-A01 · Patient 360 frame

Build one tidy frame per encounter with patient name, age at visit, provider specialty, charge, claim status (or "No claim"), paid, and number of
diagnosis codes; then compute per-specialty totals.

```python
import pandas as pd
from amerimed import CLAIMS, DIAGNOSES, ENCOUNTERS, PATIENTS, PROVIDERS
enc = pd.DataFrame(ENCOUNTERS).assign(date=lambda d: pd.to_datetime(d["date"]))
pts = pd.DataFrame(PATIENTS).assign(dob=lambda d: pd.to_datetime(d["dob"]))
dx = pd.DataFrame(DIAGNOSES, columns=["encounter_id", "code"]).groupby("encounter_id").size().rename("n_codes")
df = (enc.merge(pts[["patient_id", "name", "dob"]], on="patient_id")
      .merge(pd.DataFrame(PROVIDERS)[["provider_id", "specialty"]], on="provider_id")
      .merge(pd.DataFrame(CLAIMS)[["encounter_id", "status", "paid"]], on="encounter_id", how="left", suffixes=("", "_claim"))
      .merge(dx, left_on="encounter_id", right_index=True, how="left"))
df["age"] = ((df["date"] - df["dob"]).dt.days // 365.25).astype(int)
df["status_claim"] = df["status_claim"].fillna("No claim")
df["n_codes"] = df["n_codes"].fillna(0).astype(int)
print(df[["encounter_id", "name", "age", "specialty", "status_claim", "n_codes"]].head(4).to_string(index=False))
print(df.groupby("specialty")[["charge", "paid"]].sum().round(2).to_string())
```

Output:

```text
 encounter_id         name  age       specialty status_claim  n_codes
         1001  Maria Lopez   39 Family Medicine         Paid        1
         1002 James Carter   64      Cardiology         Paid        1
         1003   Aisha Khan   31       Emergency       Denied        1
         1004  Maria Lopez   39      Cardiology         Paid        2
                 charge    paid
specialty                      
Cardiology       7820.0  6796.0
Emergency        2230.5     0.0
Family Medicine   540.0   264.0
Orthopedics      8900.0     0.0
```

### PD-A02 · Readmissions with shift

Find 30-day revisits with pandas: sort encounters by patient and date, use `groupby().shift(-1)` to get each patient's next visit date and type, and
flag rows where the next visit is within 30 days after an Inpatient/Emergency encounter. (The sample data has none within 30 days; also show
the result for a 90-day window.)

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS).assign(date=lambda d: pd.to_datetime(d["date"])).sort_values(["patient_id", "date"])
g = df.groupby("patient_id")
df["next_date"] = g["date"].shift(-1)
df["next_id"] = g["encounter_id"].shift(-1)
df["days_to_next"] = (df["next_date"] - df["date"]).dt.days
for window in (30, 90):
    flagged = df[df["type"].isin(["Inpatient", "Emergency"]) & (df["days_to_next"] <= window)]
    if flagged.empty:
        print(f"{window} days: none")
    else:
        print(f"{window} days:")
        print(flagged[["patient_id", "encounter_id", "next_id", "days_to_next"]].astype(int).to_string(index=False))
```

Output:

```text
30 days: none
90 days:
 patient_id  encounter_id  next_id  days_to_next
        102          1002     1009            69
        103          1003     1010            70
```

### PD-A03 · Time series features

Generate a synthetic daily ER arrivals series for 90 days (seeded random Poisson with a weekly pattern), then compute 7-day rolling mean, week-over-week
change (`shift(7)`), the busiest weekday on average and resample to weekly totals.

```python
import numpy as np
import pandas as pd
rng = np.random.default_rng(7)
idx = pd.date_range("2024-01-01", periods=90, freq="D")
base = np.where(idx.dayofweek < 5, 40, 55)
s = pd.Series(rng.poisson(base), index=idx, name="arrivals")
feats = pd.DataFrame({"arrivals": s, "rolling7": s.rolling(7).mean().round(1), "wow_change": s - s.shift(7)})
print(feats.dropna().head(3).to_string())
print(s.groupby(s.index.day_name()).mean().idxmax(), s.resample("W").sum().head(3).tolist())
```

Output:

```text
            arrivals  rolling7  wow_change
2024-01-08        34      43.0        -8.0
2024-01-09        42      42.6        -3.0
2024-01-10        39      43.0         3.0
Saturday [309, 308, 302]
```

### PD-A04 · Data cleaning pipeline

Clean the messy INTAKE_LINES with pandas in a method chain: split into columns, strip whitespace, title-case names, upper-case states, parse dates
with `errors="coerce"`, drop invalid rows and report what was dropped.

```python
import pandas as pd
from amerimed import INTAKE_LINES
raw = pd.Series(INTAKE_LINES, name="raw")
parts = raw.str.split("|", expand=True)
clean = (parts.set_axis(["pid", "name", "dob", "state"], axis=1)
         .apply(lambda col: col.str.strip())
         .assign(pid=lambda d: pd.to_numeric(d["pid"], errors="coerce"),
                 name=lambda d: d["name"].str.title(),
                 dob=lambda d: pd.to_datetime(d["dob"], errors="coerce"),
                 state=lambda d: d["state"].str.upper()))
valid = clean.dropna(subset=["pid", "dob", "state"])
print(valid.assign(pid=valid["pid"].astype(int)).to_string(index=False))
print("dropped:", raw[~raw.index.isin(valid.index)].tolist())
```

Output:

```text
 pid         name        dob state
 101  Maria Lopez 1984-03-12    TX
 102 James Carter 1959-11-02    NY
 103   Aisha Khan 1992-07-25    IL
 104  Robert Chen 1975-01-30    CA
dropped: ['bad line without separators']
```

### PD-A05 · Window functions

Rank claims by billed within each payer (`groupby().rank`), compute each claim's share of the payer total (`transform("sum")`) and a running total
per payer in claim order (`cumsum`).

```python
import pandas as pd
from amerimed import CLAIMS
df = pd.DataFrame(CLAIMS)
g = df.groupby("payer")["billed"]
df["rank_in_payer"] = g.rank(ascending=False).astype(int)
df["share"] = (df["billed"] / g.transform("sum")).round(3)
df["running"] = g.cumsum()
print(df[["claim_id", "payer", "billed", "rank_in_payer", "share", "running"]].sort_values(["payer", "claim_id"]).to_string(index=False))
```

Output:

```text
claim_id    payer  billed  rank_in_payer  share  running
  C-5002    Aetna  5400.0              1  0.827   5400.0
  C-5006    Aetna   150.0              3  0.023   5550.0
  C-5008    Aetna   980.0              2  0.150   6530.0
  C-5003    Cigna  1250.5              1  1.000   1250.5
  C-5005 Medicaid  8900.0              1  1.000   8900.0
  C-5001 Medicare   180.0              3  0.069    180.0
  C-5004 Medicare   320.0              2  0.123    500.0
  C-5007 Medicare  2100.0              1  0.808   2600.0
```

### PD-A06 · MultiIndex

Create a MultiIndex series of total charge by (month, type), select one month with `.loc`, swap levels and unstack into a table.

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS).assign(month=lambda d: d["date"].str[:7])
s = df.groupby(["month", "type"])["charge"].sum()
print(s.loc["2024-01"].to_dict())
print(s.swaplevel().sort_index().unstack(fill_value=0).to_string())
```

Output:

```text
{'Emergency': 1250.5, 'Inpatient': 5400.0, 'Outpatient': 180.0}
month       2024-01  2024-02  2024-03
type                                 
Emergency    1250.5      0.0   3080.0
Inpatient    5400.0   8900.0      0.0
Outpatient    180.0    470.0    210.0
```

### PD-A07 · Merging time series (asof)

Attach to each encounter the most recent vitals reading on or before the encounter date for the same patient using `pd.merge_asof` (by patient_id).

```python
import pandas as pd
from amerimed import ENCOUNTERS, VITALS
enc = pd.DataFrame(ENCOUNTERS).assign(date=lambda d: pd.to_datetime(d["date"])).sort_values("date")
vit = pd.DataFrame(VITALS).assign(date=lambda d: pd.to_datetime(d["date"])).sort_values("date")
m = pd.merge_asof(enc, vit[["patient_id", "date", "systolic"]], on="date", by="patient_id", direction="backward")
print(m[["encounter_id", "patient_id", "date", "systolic"]].to_string(index=False))
```

Output:

```text
 encounter_id  patient_id       date  systolic
         1001         101 2024-01-05       128
         1002         102 2024-01-09       152
         1003         103 2024-01-15       118
         1004         101 2024-02-02       135
         1005         104 2024-02-11       141
         1006         105 2024-02-20       110
         1007         106 2024-03-01       165
         1008         107 2024-03-07       122
         1009         102 2024-03-18       152
         1010         103 2024-03-25       118
```

### PD-A08 · Resampling with irregular data

Given irregular vitals timestamps for one patient (several per day, gaps), resample to hourly means with `resample("h").mean()`, interpolate gaps with
`limit=2`, and show which hours stayed NaN.

```python
import pandas as pd
times = pd.to_datetime(["2024-03-01 08:05", "2024-03-01 08:40", "2024-03-01 09:10", "2024-03-01 13:20", "2024-03-01 14:55"])
s = pd.Series([72, 76, 80, 90, 84], index=times)
hourly = s.resample("h").mean()
filled = hourly.interpolate(limit=2)
print(filled.round(1).to_dict())
print([t.strftime("%H:%M") for t in filled[filled.isna()].index])
```

Output:

```text
{Timestamp('2024-03-01 08:00:00'): 74.0, Timestamp('2024-03-01 09:00:00'): 80.0, Timestamp('2024-03-01 10:00:00'): 82.5, Timestamp('2024-03-01 11:00:00'): 85.0, Timestamp('2024-03-01 12:00:00'): nan, Timestamp('2024-03-01 13:00:00'): 90.0, Timestamp('2024-03-01 14:00:00'): 84.0}
['12:00']
```

### PD-A09 · Performance: vectorization

Compute a copay column for 200,000 synthetic encounters three ways: Python loop over rows (`iterrows` on a 2,000-row sample, scaled), `apply`, and
vectorized `np.where`/arithmetic. Verify results match and print whether vectorized was fastest.

```python
import time
import numpy as np
import pandas as pd
rng = np.random.default_rng(1)
df = pd.DataFrame({"charge": rng.uniform(50, 9000, 200_000).round(2),
                   "plan": rng.choice(["Medicare", "Medicaid", "Aetna"], 200_000)})
rate = {"Medicare": 0.2, "Medicaid": 0.0, "Aetna": 0.1}
t0 = time.perf_counter()
sample = df.head(2000)
loop = [r.charge * rate[r.plan] for r in sample.itertuples()]
t_loop = (time.perf_counter() - t0) * 100
t0 = time.perf_counter()
applied = df.apply(lambda r: r["charge"] * rate[r["plan"]], axis=1)
t_apply = time.perf_counter() - t0
t0 = time.perf_counter()
vec = df["charge"] * df["plan"].map(rate)
t_vec = time.perf_counter() - t0
print(np.allclose(applied, vec), np.allclose(loop, vec[:2000]), "vectorized fastest:", t_vec < min(t_apply, t_loop))
```

Output:

```text
True True vectorized fastest: True
```

### PD-A10 · Categoricals and memory

Generate 500,000 claim rows with repeated payer/status strings and compare memory usage before/after converting them to `category` dtype
(`memory_usage(deep=True)`).

```python
import numpy as np
import pandas as pd
rng = np.random.default_rng(2)
df = pd.DataFrame({"payer": rng.choice(["Medicare", "Medicaid", "Aetna", "Cigna"], 500_000),
                   "status": rng.choice(["Paid", "Denied", "Pending"], 500_000)})
before = df.memory_usage(deep=True).sum()
after = df.astype("category").memory_usage(deep=True).sum()
print(round(before / after, 1) > 5)
```

Output:

```text
True
```

### PD-A11 · Cohort analysis

Build a simple cohort table: patients grouped by the month of their first encounter (cohort) vs months since first visit; values = number of patients
with a visit. Use `groupby` + `transform("min")` + period arithmetic.

```python
import pandas as pd
from amerimed import ENCOUNTERS
df = pd.DataFrame(ENCOUNTERS).assign(month=lambda d: pd.to_datetime(d["date"]).dt.to_period("M"))
df["cohort"] = df.groupby("patient_id")["month"].transform("min")
df["months_since"] = (df["month"] - df["cohort"]).apply(lambda x: x.n)
table = df.groupby(["cohort", "months_since"])["patient_id"].nunique().unstack(fill_value=0)
print(table.to_string())
```

Output:

```text
months_since  0  1  2
cohort               
2024-01       3  1  2
2024-02       2  0  0
2024-03       2  0  0
```

### PD-A12 · Wide report export

Produce a provider x month revenue report with row and column totals (`pivot_table(margins=True)`), formatted as currency strings, and export it to
CSV and to an HTML table.

```python
import pandas as pd
from amerimed import ENCOUNTERS, PROVIDERS
df = (pd.DataFrame(ENCOUNTERS).merge(pd.DataFrame(PROVIDERS)[["provider_id", "name"]], on="provider_id")
      .assign(month=lambda d: d["date"].str[:7]))
report = df.pivot_table(index="name", columns="month", values="charge", aggfunc="sum", fill_value=0, margins=True,
                        margins_name="Total")
formatted = report.map(lambda v: f"${v:,.2f}")
formatted.to_csv("revenue.csv")
formatted.to_html("revenue.html")
print(formatted.to_string())
```

Output:

```text
month               2024-01    2024-02    2024-03       Total
name                                                         
Dr. Laura Kim     $1,250.50      $0.00    $980.00   $2,230.50
Dr. Priya Nair    $5,400.00    $320.00  $2,100.00   $7,820.00
Dr. Samuel Ortiz      $0.00  $8,900.00      $0.00   $8,900.00
Dr. Thomas Reed     $180.00    $150.00    $210.00     $540.00
Total             $6,830.50  $9,370.00  $3,290.00  $19,490.50
```

### PD-A13 · Validation with pandas

Validate the claims frame with vectorized checks: claim id pattern, payer in allowed set, paid <= billed, no duplicate ids. Build a "problems" frame
(row index, column, problem) by concatenating the failing masks. Add two bad rows first.

```python
import pandas as pd
from amerimed import CLAIMS
df = pd.DataFrame(CLAIMS + [{**CLAIMS[0], "paid": 999.0}, {**CLAIMS[1], "claim_id": "X-1", "payer": "Acme"}])
checks = {
    ("claim_id", "bad format"): ~df["claim_id"].str.fullmatch(r"C-\d{4}"),
    ("payer", "unknown payer"): ~df["payer"].isin(["Medicare", "Medicaid", "Aetna", "Cigna"]),
    ("paid", "paid exceeds billed"): df["paid"] > df["billed"],
    ("claim_id", "duplicate"): df["claim_id"].duplicated(keep=False),
}
problems = pd.concat([pd.DataFrame({"row": df.index[mask], "column": col, "problem": msg}) for (col, msg), mask in checks.items()])
print(problems.sort_values("row").to_string(index=False))
```

Output:

```text
 row   column             problem
   0 claim_id           duplicate
   8     paid paid exceeds billed
   8 claim_id           duplicate
   9    payer       unknown payer
   9 claim_id          bad format
```

### PD-A14 · Time zone aware aggregation

Encounters happen at different sites (timezones from the patient's state). Store event timestamps in UTC, then compute daily counts by LOCAL date per
site using `tz_convert` before grouping. Show a case where UTC date and local date differ.

```python
import pandas as pd
events = pd.DataFrame({"site_tz": ["America/Los_Angeles", "America/Los_Angeles", "America/New_York", "America/Chicago"],
                       "ts_utc": pd.to_datetime(["2024-03-02 05:30", "2024-03-02 16:00", "2024-03-02 04:30", "2024-03-02 15:00"],
                                                utc=True)})
events["local_date"] = [ts.tz_convert(tz).date() for ts, tz in zip(events["ts_utc"], events["site_tz"])]
events["utc_date"] = events["ts_utc"].dt.date
print(events.groupby(["site_tz", "local_date"]).size().to_string())
print(events.loc[events["local_date"] != events["utc_date"], ["site_tz", "ts_utc"]].to_string(index=False))
```

Output:

```text
site_tz              local_date
America/Chicago      2024-03-02    1
America/Los_Angeles  2024-03-01    1
                     2024-03-02    1
America/New_York     2024-03-01    1
            site_tz                    ts_utc
America/Los_Angeles 2024-03-02 05:30:00+00:00
   America/New_York 2024-03-02 04:30:00+00:00
```

### PD-A15 · Chunked processing

Process a large CSV (300,000 generated claim rows) with `pd.read_csv(..., chunksize=50_000)`, aggregating billed per status across chunks, and confirm
it matches reading the file whole.

```python
import numpy as np
import pandas as pd
rng = np.random.default_rng(3)
pd.DataFrame({"status": rng.choice(["Paid", "Denied", "Pending"], 300_000),
              "billed": rng.uniform(50, 5000, 300_000).round(2)}).to_csv("big_claims.csv", index=False)
total = None
for chunk in pd.read_csv("big_claims.csv", chunksize=50_000):
    part = chunk.groupby("status")["billed"].sum()
    total = part if total is None else total.add(part, fill_value=0)
whole = pd.read_csv("big_claims.csv").groupby("status")["billed"].sum()
print(np.allclose(total.sort_index(), whole.sort_index()), sorted(total.index))
```

Output:

```text
True ['Denied', 'Paid', 'Pending']
```

## Expert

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

```python
import pandas as pd
from amerimed import CLAIMS, ENCOUNTERS, PATIENTS, PROVIDERS

def build_table(extra_patient=False):
    enc, pat = pd.DataFrame(ENCOUNTERS), pd.DataFrame(PATIENTS)
    prov = pd.DataFrame(PROVIDERS).rename(columns={"name": "provider_name"})
    clm = pd.DataFrame(CLAIMS)
    if extra_patient:
        pat = pd.concat([pat, pat.iloc[[0]]])
    t = (enc.merge(pat[["patient_id", "name", "insurance"]], on="patient_id", how="left", validate="many_to_one")
            .merge(prov[["provider_id", "provider_name"]], on="provider_id", how="left", validate="many_to_one")
            .merge(clm, on="encounter_id", how="left", validate="one_to_one", suffixes=("", "_claim"),
                   indicator=True))
    unbilled = t[t["_merge"] == "left_only"]
    never_seen = pat.loc[~pat["patient_id"].isin(enc["patient_id"]), "patient_id"]
    return t, unbilled["encounter_id"], never_seen, unbilled["charge"].fillna(0).sum()

t, unbilled_ids, never_seen, unbilled_amount = build_table()
print(t[["encounter_id", "name", "provider_name", "status_claim", "_merge"]].to_string(index=False))
assert len(t) == 10 and list(unbilled_ids) == [1008, 1010] and list(never_seen) == [108]
assert unbilled_amount == 210.0
assert t.loc[t.encounter_id == 1003, ["name", "provider_name", "status_claim"]].values.tolist() == [
    ["Aisha Khan", "Dr. Laura Kim", "Denied"]]
try:
    build_table(extra_patient=True)
    raise AssertionError
except pd.errors.MergeError as e:
    print("MergeError:", e)
```

Output:

```text
 encounter_id         name    provider_name status_claim    _merge
         1001  Maria Lopez  Dr. Thomas Reed         Paid      both
         1002 James Carter   Dr. Priya Nair         Paid      both
         1003   Aisha Khan    Dr. Laura Kim       Denied      both
         1004  Maria Lopez   Dr. Priya Nair         Paid      both
         1005  Robert Chen Dr. Samuel Ortiz      Pending      both
         1006  Emily Davis  Dr. Thomas Reed         Paid      both
         1007 David Wilson   Dr. Priya Nair         Paid      both
         1008  Sofia Rossi  Dr. Thomas Reed          NaN left_only
         1009 James Carter    Dr. Laura Kim       Denied      both
         1010   Aisha Khan  Dr. Thomas Reed          NaN left_only
MergeError: Merge keys are not unique in right dataset; not a many-to-one merge

Duplicates in right:
  patient_id
        101 ...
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

```python
import pandas as pd
from amerimed import ENCOUNTERS

def window_columns():
    df = pd.DataFrame(ENCOUNTERS)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["patient_id", "date"]).reset_index(drop=True)
    g = df.groupby("patient_id")
    df["visit_no"] = g.cumcount() + 1
    df["days_since_prev"] = g["date"].diff().dt.days
    df["readmit_30"] = df["days_since_prev"].le(30)
    df["running_charge"] = df["charge"].fillna(0).groupby(df["patient_id"]).cumsum()
    df["charge_rank_in_type"] = (df.groupby("type")["charge"]
                                   .rank(method="dense", ascending=False, na_option="bottom").astype(int))
    return df

df = window_columns()
print(df[["patient_id", "encounter_id", "visit_no", "days_since_prev", "readmit_30", "running_charge",
          "charge_rank_in_type"]].to_string(index=False))
r101 = df[df.patient_id == 101]
assert r101["visit_no"].tolist() == [1, 2] and r101["days_since_prev"].tolist()[1] == 28.0
assert r101["readmit_30"].tolist() == [False, True]
assert r101["running_charge"].tolist() == [180.0, 500.0]
assert df.set_index("encounter_id").loc[1005, "charge_rank_in_type"] == 1
assert df.set_index("encounter_id").loc[1010, "charge_rank_in_type"] == 5
assert int(df["readmit_30"].sum()) == 1
```

Output:

```text
 patient_id  encounter_id  visit_no  days_since_prev  readmit_30  running_charge  charge_rank_in_type
        101          1001         1              NaN       False           180.0                    3
        101          1004         2             28.0        True           500.0                    1
        102          1002         1              NaN       False          5400.0                    2
        102          1009         2             69.0       False          6380.0                    3
        103          1003         1              NaN       False          1250.5                    2
        103          1010         2             70.0       False          1250.5                    5
        104          1005         1              NaN       False          8900.0                    1
        105          1006         1              NaN       False           150.0                    4
        106          1007         1              NaN       False          2100.0                    1
        107          1008         1              NaN       False           210.0                    2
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

```python
import pandas as pd
from amerimed import ENCOUNTERS, PROVIDERS

def reports():
    df = pd.DataFrame(ENCOUNTERS).merge(pd.DataFrame(PROVIDERS)[["provider_id", "name"]], on="provider_id")
    df["month"] = df["date"].str[:7]
    wide = pd.pivot_table(df, index="name", columns="month", values="charge", aggfunc="sum", fill_value=0,
                          margins=True, margins_name="All")
    wide.columns.name = None
    long = (wide.drop(index="All", columns="All").reset_index()
                .melt(id_vars="name", var_name="month", value_name="charge"))
    ct = pd.crosstab(df["name"], [df["type"], df["status"]])
    return wide, long, ct

wide, long, ct = reports()
print(wide.to_string())
print(ct.to_string())
assert wide.loc["All", "All"] == 19490.5 and wide.loc["Dr. Priya Nair", "2024-02"] == 320.0
assert list(wide.columns) == ["2024-01", "2024-02", "2024-03", "All"]
assert long["charge"].sum() == 19490.5 and len(long) == 12
assert ct.loc["Dr. Thomas Reed", ("Outpatient", "Open")] == 2
```

Output:

```text
                  2024-01  2024-02  2024-03      All
name                                                
Dr. Laura Kim      1250.5      0.0    980.0   2230.5
Dr. Priya Nair     5400.0    320.0   2100.0   7820.0
Dr. Samuel Ortiz      0.0   8900.0      0.0   8900.0
Dr. Thomas Reed     180.0    150.0    210.0    540.0
All                6830.5   9370.0   3290.0  19490.5
type             Emergency Inpatient      Outpatient     
status              Closed    Closed Open     Closed Open
name                                                     
Dr. Laura Kim            2         0    0          0    0
Dr. Priya Nair           1         1    0          1    0
Dr. Samuel Ortiz         0         0    1          0    0
Dr. Thomas Reed          0         0    0          2    2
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

```python
import pandas as pd
from amerimed import ENCOUNTERS

def weekly():
    df = pd.DataFrame(ENCOUNTERS)
    df["date"] = pd.to_datetime(df["date"])
    s = df.set_index("date")["charge"].fillna(0)
    w = s.resample("W-MON", label="left", closed="left").sum().to_frame("revenue")
    w["rolling_4w"] = w["revenue"].rolling(4, min_periods=1).mean().round(2)
    w["cumulative"] = w["revenue"].cumsum()
    w["wow_change"] = w["revenue"].diff()
    counts = df["date"].dt.day_name().value_counts()
    busiest = sorted(counts[counts == counts.max()].index)[0]  # idxmax would pick an arbitrary tie
    return w, busiest

w, busiest = weekly()
print(w.to_string())
print("busiest:", busiest)
assert w.index[0] == pd.Timestamp("2024-01-01") and w.index.freqstr == "W-MON" and len(w) == 13
assert w.loc["2024-01-08", "revenue"] == 5400.0 and w.loc["2024-01-22", "revenue"] == 0.0
assert w["cumulative"].iloc[-1] == 19490.5
assert busiest == "Friday"
```

Output:

```text
            revenue  rolling_4w  cumulative  wow_change
date                                                   
2024-01-01    180.0      180.00       180.0         NaN
2024-01-08   5400.0     2790.00      5580.0      5220.0
2024-01-15   1250.5     2276.83      6830.5     -4149.5
2024-01-22      0.0     1707.62      6830.5     -1250.5
2024-01-29    320.0     1742.62      7150.5       320.0
2024-02-05   8900.0     2617.62     16050.5      8580.0
2024-02-12      0.0     2305.00     16050.5     -8900.0
2024-02-19    150.0     2342.50     16200.5       150.0
2024-02-26   2100.0     2787.50     18300.5      1950.0
2024-03-04    210.0      615.00     18510.5     -1890.0
2024-03-11      0.0      615.00     18510.5      -210.0
2024-03-18    980.0      822.50     19490.5       980.0
2024-03-25      0.0      297.50     19490.5      -980.0
busiest: Friday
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

```python
import time
import numpy as np
import pandas as pd

RATES = {"Medicare": 0.80, "Medicaid": 0.70, "Aetna": 0.90, "Cigna": 0.85}

def make(n):
    rng = np.random.default_rng(0)
    payer = rng.choice(list(RATES), n)
    billed = rng.uniform(50, 9000, n).round(2)
    status = rng.choice(["Paid", "Denied", "Pending"], n, p=[0.8, 0.1, 0.1])
    paid = np.where(status == "Paid", (billed * pd.Series(payer).map(RATES).to_numpy()).round(2), 0.0)
    return pd.DataFrame({"payer": payer, "billed": billed, "paid": paid, "status": status})

def slow(df):
    def row(r):
        tier = "high" if r.billed > 5000 else "mid" if r.billed > 1000 else "low"
        return pd.Series({"tier": tier, "patient_share": round(r.billed - r.paid, 2)})
    return df.apply(row, axis=1)

def fast(df):
    tier = np.select([df["billed"] > 5000, df["billed"] > 1000], ["high", "mid"], default="low")
    return pd.DataFrame({"tier": tier, "patient_share": (df["billed"] - df["paid"]).round(2)}, index=df.index)

def perf_demo(n):
    df = make(n)
    sample = df.iloc[:20_000]  # apply() on all rows would take minutes; time it on a slice and scale
    t0 = time.perf_counter()
    a = slow(sample)
    t1 = time.perf_counter()
    b = fast(df)
    t2 = time.perf_counter()
    same = a.equals(b.iloc[:20_000])
    speedup = ((t1 - t0) * n / len(sample)) / (t2 - t1)
    full = pd.concat([df, b], axis=1)
    before = full.memory_usage(deep=True).sum()
    for col in ("payer", "status", "tier"):
        full[col] = full[col].astype("category")
    after = full.memory_usage(deep=True).sum()
    return {"same": same, "speedup": round(speedup), "mem_before": before, "mem_after": after,
            "tiers": full["tier"].value_counts().to_dict()}

r = perf_demo(200_000)
print({k: v for k, v in r.items()})
assert r["same"] and r["speedup"] > 20 and r["mem_after"] < r["mem_before"] / 2
assert r["tiers"] == {"high": r["tiers"]["high"], "mid": r["tiers"]["mid"], "low": r["tiers"]["low"]}
assert sum(r["tiers"].values()) == 200_000
```

Output:

```text
{'same': True, 'speedup': 5174, 'mem_before': np.int64(37090007), 'mem_after': np.int64(5400675), 'tiers': {'mid': 89627, 'high': 89103, 'low': 21270}}
```
