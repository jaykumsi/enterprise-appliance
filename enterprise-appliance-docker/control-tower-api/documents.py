"""DocumentDB (MongoDB-compatible) data model: one collection per table, a $jsonSchema validator, and indexes.

Documents use snake_case field names. _id is the primary key value (an object for composite keys), and the
primary-key columns are also kept as ordinary fields so they can be queried by name.
"""
import datetime as dt
import json
from decimal import Decimal

from bson.decimal128 import Decimal128

_BSON = {
    "int": "int", "smallint": "int", "tinyint": "int", "bigint": "long",
    "bit": "bool",
    "decimal": "decimal", "numeric": "decimal", "money": "decimal",
    "date": "date", "datetime": "date", "datetime2": "date", "smalldatetime": "date", "datetimeoffset": "date",
}


def bson_type(col):
    return _BSON.get(col.type, "string")


def validator(table):
    props, required = {}, []
    for c in table.columns:
        props[c.snake] = {"bsonType": bson_type(c) if not c.nullable else [bson_type(c), "null"]}
        allowed = table.allowed_values(c.name)
        if allowed:
            props[c.snake]["enum"] = allowed + ([None] if c.nullable else [])
        if not c.nullable:
            required.append(c.snake)
    return {"$jsonSchema": {"bsonType": "object", "required": required, "properties": props}}


def indexes(table):
    """[(name, [(field, 1)], unique)] for unique constraints and foreign keys."""
    out = []
    for name, cols in table.uniques:
        out.append((name.lower(), [(table.column(c).snake, 1) for c in cols], True))
    for fk in table.foreign_keys:
        out.append((f"ix_{'_'.join(table.column(c).snake for c in fk.columns)}",
                    [(table.column(c).snake, 1) for c in fk.columns], False))
    return out


def _value(col, v):
    if v is None:
        return None
    t = col.type
    if t in ("decimal", "numeric", "money"):
        return Decimal128(v if isinstance(v, Decimal) else Decimal(str(v)))
    if t == "date":
        return dt.datetime.fromisoformat(v)
    if t in ("datetime", "datetime2", "smalldatetime", "datetimeoffset"):
        d = dt.datetime.fromisoformat(v.replace("Z", "+00:00"))
        return d.astimezone(dt.timezone.utc).replace(tzinfo=None) if d.tzinfo else d
    return v


def document(table, row):
    doc = {c.snake: _value(c, row.get(c.name)) for c in table.columns}
    pk = [table.column(c).snake for c in table.primary_key]
    doc["_id"] = doc[pk[0]] if len(pk) == 1 else {k: doc[k] for k in pk}
    return doc


def mongosh_script(tables, database, company):
    """A mongosh script that recreates the data model: `mongosh "<connection string>" <file>`."""
    lines = [
        f"// {company}: DocumentDB / MongoDB data model generated from the company's SQL Server DDL.",
        f"// Run: mongosh \"mongodb://<user>:<password>@localhost:27017/?directConnection=true\" {company}-documentdb-ddl.js",
        f"const target = db.getSiblingDB({json.dumps(database)});",
        "",
    ]
    for t in tables:
        lines.append(f"// {t.name}: _id is the primary key ({', '.join(t.column(c).snake for c in t.primary_key)})")
        lines.append(f"target.createCollection({json.dumps(t.snake)}, {{ validator: "
                     f"{json.dumps(validator(t), indent=2)} }});")
        for name, keys, unique in indexes(t):
            spec = "{ " + ", ".join(f"{json.dumps(k)}: {v}" for k, v in keys) + " }"
            opts = f"{{ name: {json.dumps(name)}{', unique: true' if unique else ''} }}"
            lines.append(f"target.getCollection({json.dumps(t.snake)}).createIndex({spec}, {opts});")
        lines.append("")
    return "\n".join(lines)
