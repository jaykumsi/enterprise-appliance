# Company datasets

Nine fictional companies from the Tinitiate SQL course, each packaged as a downloadable lakehouse project. Every company keeps its course tables unchanged, so the SQL you practised carries straight over, and adds ten or more related tables (staff, addresses, history, billing and more) so the data looks like a real source system.

Each dataset has the same layout: CSV, JSON and Parquet copies of every table, Databricks Bronze/Silver scripts, a data guide and a project brief.

| Company | Domain | Tables | Rows | Guide | Project | Download |
|---|---|---:|---:|---|---|---|
| Maple & Main Stores | Retail | 18 | 3,276 | [README](retail-maple-main-stores/lakehouse/README.md) | [PROJECT](retail-maple-main-stores/lakehouse/PROJECT.md) | [lakehouse.zip](retail-maple-main-stores/lakehouse.zip) (200.5 KB) |
| Harborstone Bank | Banking / Finance | 19 | 5,100 | [README](bank-harborstone/lakehouse/README.md) | [PROJECT](bank-harborstone/lakehouse/PROJECT.md) | [lakehouse.zip](bank-harborstone/lakehouse.zip) (313.4 KB) |
| Novacrest Pharmaceuticals | Pharma | 17 | 6,443 | [README](pharma-novacrest/lakehouse/README.md) | [PROJECT](pharma-novacrest/lakehouse/PROJECT.md) | [lakehouse.zip](pharma-novacrest/lakehouse.zip) (338.3 KB) |
| AmeriMed Healthcare | Healthcare | 17 | 2,831 | [README](healthcare-amerimed/lakehouse/README.md) | [PROJECT](healthcare-amerimed/lakehouse/PROJECT.md) | [lakehouse.zip](healthcare-amerimed/lakehouse.zip) (197.1 KB) |
| Permian Ridge Energy | Oil | 18 | 3,578 | [README](oil-permian-ridge/lakehouse/README.md) | [PROJECT](oil-permian-ridge/lakehouse/PROJECT.md) | [lakehouse.zip](oil-permian-ridge/lakehouse.zip) (217.6 KB) |
| Maple & Main Supply Chain | Retail Supply Chain | 18 | 2,775 | [README](retail-supply-chain-maple-main/lakehouse/README.md) | [PROJECT](retail-supply-chain-maple-main/lakehouse/PROJECT.md) | [lakehouse.zip](retail-supply-chain-maple-main/lakehouse.zip) (185.0 KB) |
| Maple & Main Distribution | Retail Logistics | 16 | 4,226 | [README](retail-logistics-maple-main/lakehouse/README.md) | [PROJECT](retail-logistics-maple-main/lakehouse/PROJECT.md) | [lakehouse.zip](retail-logistics-maple-main/lakehouse.zip) (231.6 KB) |
| Everyday Bazaar | E-commerce | 17 | 263,700 | [README](ecommerce-everyday-bazaar/lakehouse/README.md) | [PROJECT](ecommerce-everyday-bazaar/lakehouse/PROJECT.md) | [lakehouse.zip](ecommerce-everyday-bazaar/lakehouse.zip) (12.4 MB) |
| Ridgeline Securities | Brokerage | 18 | 21,914 | [README](brokerage-ridgeline/lakehouse/README.md) | [PROJECT](brokerage-ridgeline/lakehouse/PROJECT.md) | [lakehouse.zip](brokerage-ridgeline/lakehouse.zip) (1.9 MB) |

## For students

1. Download the zip for the company you were assigned and unzip it.
2. Read `README.md` for the tables and rules, then `PROJECT.md` for the tasks.
3. Load the files on Databricks with the scripts in `sql/`, or into any database from the CSV files.

## For instructors

Rebuild everything from the course definitions with:

```bash
python domains/full_model/build_domains.py
python domains/full_model/test_domains.py   # checks every stated business rule (needs duckdb)
python build_site.py                          # refresh the site pages
```

The course tables come straight from the course. The added tables are generated in `domains/full_model/extensions.py`.

The script reads the course in `domains/SQL/Excerises` (set `TINITIATE_SQL_DIR` to use another copy), validates keys, foreign keys and CHECK rules, and rewrites each company's `lakehouse/`, `lakehouse.zip` and `sql/full/`. It needs Python 3.9+ and `pyarrow`.

All data is fictional and for training only.
