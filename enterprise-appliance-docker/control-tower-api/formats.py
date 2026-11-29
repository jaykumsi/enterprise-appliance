"""Serialise table rows as csv, json (JSON Lines), parquet, xml and zipped csv."""
import csv
import io
import json
import zipfile
from decimal import Decimal
from xml.sax.saxutils import escape

import pyarrow as pa
import pyarrow.parquet as pq

FORMATS = {
    # format: (file extension, content type)
    "zipped": ("csv.zip", "application/zip"),
    "csv": ("csv", "text/csv"),
    "parquet": ("parquet", "application/vnd.apache.parquet"),
    "json": ("jsonl", "application/x-ndjson"),
    "xml": ("xml", "application/xml"),
}


def _columns(table, rows, delta=None):
    cols = [(c.snake, c.name, c) for c in table.columns]
    if delta if delta is not None else (rows and "change_type" in rows[0]):
        cols += [("change_type", "change_type", None), ("change_ts", "change_ts", None), ("batch_id", "batch_id", None)]
        if rows and "seq" in rows[0]:   # stream archive: overall order of the events
            cols.append(("seq", "seq", None))
    return cols


def _text(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)


def to_csv(table, rows, delta=None) -> bytes:
    cols = _columns(table, rows, delta)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([c[0] for c in cols])
    for r in rows:
        w.writerow([_text(r.get(src)) for _, src, _ in cols])
    return buf.getvalue().encode("utf-8")


def _json_value(v):
    if isinstance(v, Decimal):
        return float(v) if v != v.to_integral_value() else int(v)
    return v


def to_json(table, rows, delta=None) -> bytes:
    cols = _columns(table, rows, delta)
    lines = [json.dumps({name: _json_value(r.get(src)) for name, src, _ in cols}, ensure_ascii=False) for r in rows]
    return ("\n".join(lines) + "\n").encode("utf-8") if lines else b""


def to_xml(table, rows, delta=None) -> bytes:
    cols = _columns(table, rows, delta)
    out = ['<?xml version="1.0" encoding="UTF-8"?>', f"<{table.snake}>"]
    for r in rows:
        fields = "".join(
            f"<{name}/>" if r.get(src) is None else f"<{name}>{escape(_text(r.get(src)))}</{name}>"
            for name, src, _ in cols)
        out.append(f"  <row>{fields}</row>")
    out.append(f"</{table.snake}>")
    return ("\n".join(out) + "\n").encode("utf-8")


def _arrow_type(col):
    t, a = col.type, col.args
    if t in ("int", "smallint", "tinyint"):
        return pa.int32()
    if t == "bigint":
        return pa.int64()
    if t == "bit":
        return pa.bool_()
    if t in ("decimal", "numeric"):
        return pa.decimal128(a[0], a[1]) if len(a) == 2 else pa.decimal128(38, 10)
    if t == "money":
        return pa.decimal128(19, 4)
    if t == "date":
        return pa.date32()
    if t in ("datetime", "datetime2", "smalldatetime"):
        return pa.timestamp("ms")
    if t == "datetimeoffset":
        return pa.timestamp("ms", tz="UTC")
    return pa.string()


def _arrow_values(col, values):
    t = col.type
    if t == "date":
        import datetime as dt
        return [None if v is None else dt.date.fromisoformat(v) for v in values]
    if t in ("datetime", "datetime2", "smalldatetime", "datetimeoffset"):
        import datetime as dt
        out = []
        for v in values:
            if v is None:
                out.append(None)
                continue
            d = dt.datetime.fromisoformat(v.replace("Z", "+00:00"))
            if t == "datetimeoffset":
                d = d.astimezone(dt.timezone.utc)
            out.append(d)
        return out
    return values


def to_parquet(table, rows, delta=None) -> bytes:
    cols = _columns(table, rows, delta)
    arrays, fields = [], []
    for name, src, col in cols:
        values = [r.get(src) for r in rows]
        typ = _arrow_type(col) if col else (pa.int32() if name == "batch_id" else pa.int64() if name == "seq"
                                             else pa.string())
        arrays.append(pa.array(_arrow_values(col, values) if col else values, type=typ))
        fields.append(pa.field(name, typ, nullable=True if col is None else col.nullable))
    buf = io.BytesIO()
    pq.write_table(pa.Table.from_arrays(arrays, schema=pa.schema(fields)), buf, compression="snappy")
    return buf.getvalue()


def to_zipped(table, rows, delta=None, name=None) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(name or f"{table.snake}.csv", to_csv(table, rows, delta))
    return buf.getvalue()


WRITERS = {"zipped": to_zipped, "csv": to_csv, "parquet": to_parquet, "json": to_json, "xml": to_xml}
