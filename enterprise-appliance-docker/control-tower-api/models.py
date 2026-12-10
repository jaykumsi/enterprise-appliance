"""Translate the parsed T-SQL data model into Postgres DDL and DynamoDB CreateTable definitions."""
import re

from tsql import Table, snake

_LEN_TRIM = re.compile(r"LEN\(LTRIM\(RTRIM\((\w+)\)\)\)", re.I)


def pg_type(col) -> str:
    t, a = col.type, col.args
    if t == "int":
        return "integer"
    if t in ("bigint", "smallint"):
        return t
    if t == "tinyint":
        return "smallint"
    if t == "bit":
        return "boolean"
    if t in ("decimal", "numeric"):
        return f"numeric({a[0]},{a[1]})" if len(a) == 2 else "numeric"
    if t == "money":
        return "numeric(19,4)"
    if t == "date":
        return "date"
    if t in ("datetime", "datetime2", "smalldatetime"):
        return f"timestamp({min(int(a[0]), 6)})" if a else "timestamp"
    if t == "datetimeoffset":
        return f"timestamptz({min(int(a[0]), 6)})" if a else "timestamptz"
    if t in ("varchar", "nvarchar", "char", "nchar"):
        base = "char" if t in ("char", "nchar") else "varchar"
        return "text" if not a or str(a[0]).lower() == "max" else f"{base}({a[0]})"
    raise ValueError(f"No Postgres mapping for type {t}")


def _pg_expr(expr: str, table: Table) -> str:
    """Translate a T-SQL CHECK/DEFAULT expression: LEN(LTRIM(RTRIM(x))) and column names."""
    expr = _LEN_TRIM.sub(r"length(trim(\1))", expr)
    names = {c.name for c in table.columns}
    out, parts = [], re.split(r"('(?:[^']|'')*')", expr)  # keep string literals untouched
    for p in parts:
        if p.startswith("'"):
            out.append(p)
        else:
            out.append(re.sub(r"\b[A-Za-z_]\w*\b", lambda m: snake(m.group(0)) if m.group(0) in names else m.group(0), p))
    return "".join(out)


def _pg_default(col):
    if col.default is None:
        return ""
    d = col.default.strip()
    while d.startswith("(") and d.endswith(")"):
        d = d[1:-1].strip()
    if col.type == "bit":
        d = "true" if d in ("1", "'1'") else "false"
    elif d.lower() in ("getdate()", "sysdatetime()", "getutcdate()", "sysutcdatetime()", "sysdatetimeoffset()"):
        d = "now()"
    return f" DEFAULT {d}"


def _ident_list(cols):
    return ", ".join(snake(c) for c in cols)


def postgres_ddl(tables: list, company: str) -> str:
    schema = tables[0].schema
    lines = [
        f"-- {company}: Postgres data model generated from the company's SQL Server DDL (sql/full/schema_solution.sql).",
        "-- Run it in an empty database. Identifiers use snake_case.",
        "",
        f"CREATE SCHEMA IF NOT EXISTS {schema};",
        "",
    ]
    for t in tables:
        body = []
        for c in t.columns:
            body.append(f"    {c.snake} {pg_type(c)}{'' if c.nullable else ' NOT NULL'}{_pg_default(c)}")
        body.append(f"    CONSTRAINT {t.pk_name.lower()} PRIMARY KEY ({_ident_list(t.primary_key)})")
        for name, cols in t.uniques:
            body.append(f"    CONSTRAINT {name.lower()} UNIQUE ({_ident_list(cols)})")
        for name, expr in t.checks:
            body.append(f"    CONSTRAINT {name.lower()} CHECK ({_pg_expr(expr, t)})")
        for fk in t.foreign_keys:
            ref = next(x for x in tables if x.name == fk.ref_table)
            body.append(f"    CONSTRAINT {fk.name.lower()} FOREIGN KEY ({_ident_list(fk.columns)}) "
                        f"REFERENCES {schema}.{ref.snake} ({_ident_list(fk.ref_columns)})")
        lines.append(f"CREATE TABLE {schema}.{t.snake} (\n" + ",\n".join(body) + "\n);")
        lines.append("")
    return "\n".join(lines)


def _dynamo_type(col):
    return "N" if col.type in ("int", "bigint", "smallint", "tinyint", "decimal", "numeric", "money") else "S"


def dynamodb_item(table: Table, row: dict) -> dict:
    """A row as a DynamoDB item (boto3 resource format): snake_case names, numbers as Decimal, nulls left out
    (DynamoDB best practice, and index keys can't be null)."""
    from decimal import Decimal
    item = {}
    for c in table.columns:
        v = row.get(c.name)
        if v is None:
            continue
        if isinstance(v, bool):
            item[c.snake] = v
        elif isinstance(v, (int, Decimal)):
            item[c.snake] = Decimal(v)
        else:
            item[c.snake] = str(v)
    return item


def dynamodb_table_name(slug: str, table: Table) -> str:
    return f"{slug}-{table.snake.replace('_', '-')}"


def dynamodb_definitions(tables: list, slug: str) -> list:
    """One CreateTable request per table: primary key as hash (+range), and a GSI per foreign key column."""
    defs = []
    for t in tables:
        attrs = {}
        key_schema = []
        for i, col_name in enumerate(t.primary_key[:2]):
            col = t.column(col_name)
            attrs[col.snake] = _dynamo_type(col)
            key_schema.append({"AttributeName": col.snake, "KeyType": "HASH" if i == 0 else "RANGE"})
        gsis = []
        for fk in t.foreign_keys:
            if fk.ref_table == t.name or len(fk.columns) != 1 or fk.columns[0] in t.primary_key:
                continue
            col = t.column(fk.columns[0])
            attrs[col.snake] = _dynamo_type(col)
            gsis.append({
                "IndexName": f"gsi_{col.snake}",
                "KeySchema": [{"AttributeName": col.snake, "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            })
        d = {
            "TableName": dynamodb_table_name(slug, t),
            "AttributeDefinitions": [{"AttributeName": k, "AttributeType": v} for k, v in attrs.items()],
            "KeySchema": key_schema,
            "BillingMode": "PAY_PER_REQUEST",
        }
        if gsis:
            d["GlobalSecondaryIndexes"] = gsis
        defs.append(d)
    return defs
