"""Tables added on the S3 card: a name, columns and an optional parent table.

They join the company's own tables in S3 initial loads and delta batches. Each gets generated starting rows, and from
there the generator treats it like any other table:
- with a date column (or a parent that is a transaction table) it is a transaction table that grows with the data size
  and gets cloned, dated rows;
- without one it is a small master table (about 25 rows, a few new ones per delta batch).
A parent adds a foreign-key column (the parent's primary key), and every row points to an existing parent row. The child
of a transaction table (order_notes under Orders) is deleted together with its parent row in delta batches.
"""
import datetime as dt
import random
import re
from decimal import Decimal

from tsql import Column, ForeignKey, Table, snake

# page type -> (T-SQL type, args, label)
TYPES = {
    "text": ("nvarchar", (100,), "Text"),
    "number": ("int", (), "Whole number"),
    "decimal": ("decimal", (12, 2), "Decimal (12,2)"),
    "date": ("date", (), "Date"),
    "datetime": ("datetime2", (), "Date and time"),
    "boolean": ("bit", (), "Yes / no"),
    "choice": ("varchar", (30,), "Choice (list of values)"),
}
NAME = re.compile(r"^[a-z][a-z0-9_]{0,39}$")
VALUE = re.compile(r"^[A-Za-z0-9 _.\-]{1,30}$")
RESERVED = {"change_type", "change_ts", "batch_id", "seq"}
MAX_TABLES = 10
MAX_COLUMNS = 20
MASTER_ROWS = 25
EVENT_ROWS = 60
_DATES = ("date", "datetime")

_FIRST = ["Ava", "Ben", "Chloe", "Dev", "Elena", "Farid", "Grace", "Hiro", "Isla", "Jonas", "Kira", "Liam", "Maya",
          "Noah", "Olu", "Priya", "Quinn", "Rosa", "Sam", "Tara", "Umar", "Vera", "Wes", "Yuki", "Zara"]
_LAST = ["Adams", "Brooks", "Chen", "Diaz", "Evans", "Fischer", "Garcia", "Hughes", "Iyer", "Jones", "Khan", "Lopez",
         "Martin", "Nguyen", "Okafor", "Patel", "Reyes", "Smith", "Turner", "Walsh"]
_CITIES = ["Austin", "Boston", "Chicago", "Denver", "Houston", "Miami", "Phoenix", "Portland", "Seattle", "Tampa"]
_WORDS = ["Alpha", "Bravo", "Cedar", "Delta", "Ember", "Falcon", "Granite", "Harbor", "Indigo", "Juniper", "Krypton",
          "Lumen", "Maple", "Nova", "Onyx", "Pioneer", "Quartz", "Ridge", "Summit", "Willow"]


def pk_name(table):
    return f"{table}_id"


def _clean_name(value, what):
    name = str(value or "").strip().lower().replace(" ", "_").replace("-", "_")
    if not NAME.match(name):
        raise ValueError(f"{what} '{value}': use lower-case letters, digits and _, starting with a letter (up to 40).")
    return name


def validate(defn, company_tables, existing):
    """A clean definition {name, parent, columns}, or ValueError with a message for the page."""
    if len(existing) >= MAX_TABLES:
        raise ValueError(f"At most {MAX_TABLES} added tables. Remove one first.")
    name = _clean_name(defn.get("name"), "Table name")
    taken = {t.snake for t in company_tables} | {snake(t.name) for t in company_tables} | {d["name"] for d in existing}
    if name in taken:
        raise ValueError(f"There is already a table called {name}.")
    by = {t.name: t for t in company_tables}
    parent = defn.get("parent") or None
    if parent and parent not in by:
        raise ValueError(f"Unknown parent table {parent}.")
    seen = {pk_name(name)}
    if parent:
        seen.add(snake(by[parent].primary_key[0]))
    cols = []
    for c in defn.get("columns") or []:
        if not str(c.get("name") or "").strip():
            continue   # an empty row on the form
        cname = _clean_name(c.get("name"), "Column name")
        if cname in RESERVED:
            raise ValueError(f"{cname} is added to delta files automatically; pick another column name.")
        if cname in seen:
            raise ValueError(f"Column {cname} is there twice (the table already has {', '.join(sorted(seen))}).")
        seen.add(cname)
        ctype = c.get("type")
        if ctype not in TYPES:
            raise ValueError(f"Column {cname}: type must be one of {', '.join(TYPES)}.")
        out = {"name": cname, "type": ctype}
        if ctype == "choice":
            raw = c.get("values") or []
            if isinstance(raw, str):
                raw = raw.split(",")
            values = list(dict.fromkeys(str(v).strip() for v in raw if str(v).strip()))
            if not 2 <= len(values) <= 10 or not all(VALUE.match(v) for v in values):
                raise ValueError(f"Column {cname}: give 2 to 10 comma-separated values (letters, digits, space, _ . -).")
            out["values"] = values
        cols.append(out)
    if not cols:
        raise ValueError("Add at least one column.")
    if len(cols) > MAX_COLUMNS:
        raise ValueError(f"At most {MAX_COLUMNS} columns.")
    return {"name": name, "parent": parent, "columns": cols}


def _transactional(tables):
    tx = set()
    for t in tables:
        if any(c.type in ("date", "datetime", "datetime2", "smalldatetime", "datetimeoffset") for c in t.columns) \
                or any(p in tx for p in t.parents()):
            tx.add(t.name)
    return tx


def kind(defn, company_tables):
    """'transaction' or 'master', the way the generator will treat the table."""
    tx = _transactional(company_tables)
    dated = any(c["type"] in _DATES for c in defn["columns"])
    return "transaction" if dated or (defn.get("parent") in tx) else "master"


def _anchor(table, row):
    for c in table.columns:
        if c.type in ("date", "datetime", "datetime2", "smalldatetime", "datetimeoffset") and row.get(c.name):
            return dt.date.fromisoformat(row[c.name][:10])
    return None


def _value(rng, col, i, day):
    n, t = col["name"], col["type"]
    if t == "text":
        first, last = rng.choice(_FIRST), rng.choice(_LAST)
        if "email" in n:
            return f"{first.lower()}.{last.lower()}{i}@example.com"
        if "city" in n:
            return rng.choice(_CITIES)
        if n == "name" or n.endswith("_name") or n.endswith("name"):
            return f"{first} {last}"
        if any(k in n for k in ("code", "ref", "number", "sku")):
            return f"{n[:3].upper()}-{i:05d}"
        return f"{n.replace('_', ' ').capitalize()} {rng.choice(_WORDS)}"
    if t == "number":
        if any(k in n for k in ("qty", "quantity", "count")):
            return rng.randint(1, 20)
        if "age" in n:
            return rng.randint(18, 90)
        return rng.randint(1, 1000)
    if t == "decimal":
        if any(k in n for k in ("hour", "duration", "rate", "score", "weight")):
            return (Decimal(rng.randint(25, 1200)) / 100).quantize(Decimal("0.01"))
        return (Decimal(rng.randint(500, 500_000)) / 100).quantize(Decimal("0.01"))
    if t == "date":
        return day.isoformat()
    if t == "datetime":
        return f"{day.isoformat()}T{rng.randint(7, 20):02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}.000"
    if t == "boolean":
        return rng.random() < 0.5
    return rng.choice(col["values"])


def build(defs, company_tables, data, last_date):
    """([Table], {table name: starting rows}) for the added tables, in the order given."""
    by = {t.name: t for t in company_tables}
    tx = _transactional(company_tables)
    schema = company_tables[0].schema
    tables, seeds = [], {}
    for d in defs:
        name, pk = d["name"], pk_name(d["name"])
        parent = by.get(d.get("parent") or "")
        cols, fks, checks = [Column(pk, "int", (), False)], [], []
        if parent:
            ppk = parent.primary_key[0]
            cols.append(Column(ppk, "int", (), False))
            fks.append(ForeignKey(f"FK_{name}_{parent.name}", [ppk], parent.name, [ppk]))
        for c in d["columns"]:
            typ, args, _ = TYPES[c["type"]]
            cols.append(Column(c["name"], typ, args, True))
            if c["type"] == "choice":
                checks.append((f"CK_{name}_{c['name']}",
                               f"{c['name']} IN (" + ", ".join("'" + v.replace("'", "''") + "'" for v in c["values"]) + ")"))
        table = Table(schema, name, cols, [pk], f"PK_{name}", [], checks, fks)
        rng = random.Random(f"custom-table:{name}")
        dated = any(c["type"] in _DATES for c in d["columns"])
        # (parent key, date) for each starting row
        if parent and parent.name in tx:     # a child row or two for every parent row, dated just after the parent
            plan = []
            for r in data[parent.name]:
                day = _anchor(parent, r) or last_date - dt.timedelta(days=rng.randint(0, 364))
                plan += [(r[ppk], min(last_date, day + dt.timedelta(days=rng.randint(0, 3))))
                         for _ in range(rng.choice((1, 1, 2)))]
        else:
            count = EVENT_ROWS if dated else MASTER_ROWS
            keys = [r[ppk] for r in data[parent.name]] if parent else [None]
            plan = [(rng.choice(keys), last_date - dt.timedelta(days=rng.randint(0, 364))) for _ in range(count)]
        rows = []
        for i, (key, day) in enumerate(plan, 1):
            row = {pk: i}
            if parent:
                row[ppk] = key
            for c in d["columns"]:
                row[c["name"]] = _value(rng, c, i, day)
            rows.append(row)
        tables.append(table)
        seeds[name] = rows
        if dated or (parent and parent.name in tx):
            tx.add(name)
    return tables, seeds


def describe(defn, company_tables):
    """Short text for the page: the columns as name type."""
    by = {t.name: t for t in company_tables}
    cols = [f"{pk_name(defn['name'])} (key)"]
    if defn.get("parent") and defn["parent"] in by:
        cols.append(f"{snake(by[defn['parent']].primary_key[0])} → {by[defn['parent']].snake}")
    for c in defn["columns"]:
        cols.append(f"{c['name']} {c['type']}" + (f" [{', '.join(c['values'])}]" if c.get("values") else ""))
    return cols
