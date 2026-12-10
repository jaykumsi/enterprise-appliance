# Tinitiate training

Open [index.html](index.html) to browse the nine fictional companies. Each company lives in `domains/<company>/`
with a home page, an Assignments tab, a Control Tower tab and an `sql` subfolder with its data and assignments.
See [domains/README.md](domains/README.md) for the layout.

Every company also has a **Domain guide** tab (`domains/<company>/domain.html`): the business, the data model, the AWS architecture, how data moves from source to target (batch loads, deltas, CDC streaming, the data lake), how the reports work, and an interview kit with a pitch and model answers. The text is `domains/<company>/domain-and-architecture.md`, written by `domain_guides.py` from the company-specific content in `domain_guides_data.py`; edit those, not the generated files.

Each company's data is a full source system, the way a real company has it: the SQL course's tables plus the 11 to 14 tables around them (people, reference data, details, history), 16 to 19 tables in all. The SQL scripts are in `domains/<company>/sql/full/`, the same data as CSV, JSON and Parquet with a Databricks project in `domains/<company>/lakehouse/`. AWS Control Tower loads every table. `domains/full_model/build_domains.py` generates them; see [domains/README.md](domains/README.md).

For SQL, start with the [domain assignments and hard interview practice](domains/SQL/Excerises/DOMAIN_ASSIGNMENTS.md). Student assignments are in each company's `sql/questions` folder, with matching private instructor files in its `sql/solutions` folder.

Every SQL domain has all 132 subtopics, with 15 Beginner, 15 Intermediate and 15 Advanced questions per subtopic: 5,940 levelled questions per domain. Practice and interview handouts use identical canonical IDs and prompts.

For Python, AmeriMed Healthcare has a Python tab (`domains/healthcare-amerimed/python.html`) with 57 topics × (15 Beginner + 15 Intermediate + 15 Advanced + 5 Expert) plus 6 capstone projects = 2,856 questions on the AmeriMed data. Expert questions and capstones end with acceptance checks students run themselves. Student questions are in `domains/healthcare-amerimed/python/questions` and instructor answers in `domains/healthcare-amerimed/python/solutions`. Any company that gets a `python/` folder gets the same tab when the site is rebuilt.

The [earlier cross-subject draft](interview-practice-bank/catalog.md) remains available for other training subjects. Its SQL section is superseded by the domain assignments above.

Rebuild the HTML pages with `python build_site.py`.
