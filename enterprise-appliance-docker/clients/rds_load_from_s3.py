#!/usr/bin/env python3
"""Load a company's S3 landing zone into its Amazon RDS (PostgreSQL) tables: the initial load, then the delta batches.

It does what aws_s3.table_import_from_s3 does on RDS for PostgreSQL, and what the Control Tower page's RDS "Load from S3"
tab does, from your own machine:

  1. Initial load: empties the tables, then COPYs every part file of s3://<company>-landing-zone/<format>/<size>/initial/
     into them, parent tables first.
  2. Delta batches: applies each batch in s3://<company>-landing-zone/<format>/<size>/delta/batch-NNNN/ that the database
     doesn't have yet, one transaction per batch: INSERT rows parent tables first, then UPDATE rows (the last one per row),
     then DELETE rows child tables first, so every foreign key stays valid.

What's been loaded is kept in <database>.public.control_tower_loads, the same table the page uses, so you can load with
the page and carry on with this script (or the other way round).

Before you run it, on the Control Tower page:
  - Amazon RDS, Data model tab: Create data model (DDL)
  - Amazon S3: create the bucket and an initial load (CSV is simplest), plus any delta batches

Install:  pip install boto3 "psycopg[binary]"      (and pyarrow, to read Parquet files)

Examples:
  python rds_load_from_s3.py                           # the size already loaded, or small: initial load (if needed) + new deltas
  python rds_load_from_s3.py --size medium --reload    # empty the tables and load the medium initial load again
  python rds_load_from_s3.py --deltas-only             # only apply new delta batches
  python rds_load_from_s3.py --status                  # show what's loaded and what's waiting in S3
"""
import argparse
import csv
import datetime
import io
import json
import os
import sys
import time
import zipfile

import boto3
import psycopg
from botocore.config import Config
from botocore.exceptions import ClientError
from psycopg import sql

DEFAULT_COMPANY = None   # filled in when downloaded from a company's Control Tower page
FORMATS = ["csv", "zipped", "json", "parquet"]   # formats read, best first (XML isn't read)
EXT = {"csv": "csv", "zipped": "csv.zip", "json": "jsonl", "parquet": "parquet"}
STATE_TABLE = "public.control_tower_loads"


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------- S3 ----------

def s3_client(endpoint):
    return boto3.client("s3", endpoint_url=endpoint, region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
                        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID", "test"),
                        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY", "test"),
                        config=Config(s3={"addressing_style": "path"}))


def get_json(s3, bucket, key):
    try:
        return json.loads(s3.get_object(Bucket=bucket, Key=key)["Body"].read())
    except ClientError as e:
        if e.response["Error"]["Code"] in ("NoSuchKey", "404", "NotFound"):
            return None
        raise


def keys(s3, bucket, prefix):
    out = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix):
        out += [o["Key"] for o in page.get("Contents", [])]
    return sorted(out)


def initial_format(s3, bucket, size):
    """The best readable format with a finished initial load of this size, or None."""
    for fmt in FORMATS:
        if get_json(s3, bucket, f"{fmt}/{size}/initial/_manifest.json"):
            return fmt
    return None


def s3_batches(s3, bucket, size):
    """[(batch number, best readable format or None)] for the size's delta batches in S3."""
    state = get_json(s3, bucket, f"_control_tower/{size}/state.json") or {}
    out = []
    for b in state.get("batches", []):
        fmts = b.get("formats") or FORMATS
        out.append((b["batch"], next((f for f in FORMATS if f in fmts), None)))
    return out


def csv_value(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if hasattr(v, "isoformat"):
        return v.isoformat()
    return str(v)


def as_csv(s3, bucket, key, fmt, columns):
    """A landing-zone file as CSV bytes with a header row, ready for COPY."""
    body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
    if fmt == "csv":
        return body
    if fmt == "zipped":
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            return z.read(z.namelist()[0])
    if fmt == "json":
        rows = [json.loads(line) for line in body.decode("utf-8").splitlines() if line.strip()]
    else:
        try:
            import pyarrow.parquet as pq
        except ImportError:
            sys.exit("Reading Parquet files needs pyarrow: pip install pyarrow")
        rows = pq.read_table(io.BytesIO(body)).to_pylist()
    cols = columns + [k for k in ("change_type", "change_ts", "batch_id") if rows and k in rows[0]]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    for r in rows:
        w.writerow([csv_value(r.get(c)) for c in cols])
    return buf.getvalue().encode("utf-8")


# ---------- Postgres ----------

def tables_in_order(c):
    """[(schema, table, [columns], [primary key columns])], parent tables first."""
    rows = c.execute("""
        SELECT table_schema, table_name FROM information_schema.tables
        WHERE table_type = 'BASE TABLE' AND table_schema NOT IN ('pg_catalog', 'information_schema', 'public')""").fetchall()
    if not rows:
        sys.exit("The database has no tables yet. On the Control Tower page: Amazon RDS > Data model > Create data model (DDL).")
    info = {}
    for schema, table in rows:
        cols = [r[0] for r in c.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = %s "
                                        "AND table_name = %s ORDER BY ordinal_position", (schema, table)).fetchall()]
        pk = [r[0] for r in c.execute("""
            SELECT k.column_name FROM information_schema.table_constraints t
            JOIN information_schema.key_column_usage k USING (constraint_schema, constraint_name)
            WHERE t.constraint_type = 'PRIMARY KEY' AND t.table_schema = %s AND t.table_name = %s
            ORDER BY k.ordinal_position""", (schema, table)).fetchall()]
        parents = {r[0] for r in c.execute("""
            SELECT DISTINCT p.relname FROM pg_constraint f
            JOIN pg_class ch ON ch.oid = f.conrelid JOIN pg_class p ON p.oid = f.confrelid
            JOIN pg_namespace n ON n.oid = ch.relnamespace
            WHERE f.contype = 'f' AND n.nspname = %s AND ch.relname = %s""", (schema, table)).fetchall()} - {table}
        info[table] = (schema, cols, pk, parents)
    ordered, done = [], set()
    while len(ordered) < len(info):   # parents before children
        ready = sorted(t for t, v in info.items() if t not in done and v[3] <= done | (v[3] - set(info)))
        if not ready:
            ready = sorted(t for t in info if t not in done)
        for t in ready:
            ordered.append(t)
            done.add(t)
    return [(info[t][0], t, info[t][1], info[t][2]) for t in ordered]


def load_state(c):
    c.execute(f"CREATE TABLE IF NOT EXISTS {STATE_TABLE} (id int PRIMARY KEY, state jsonb NOT NULL)")
    row = c.execute(f"SELECT state FROM {STATE_TABLE} WHERE id = 1").fetchone()
    return row[0] if row else {}


def save_state(c, state):
    c.execute(f"INSERT INTO {STATE_TABLE} (id, state) VALUES (1, %s) ON CONFLICT (id) DO UPDATE SET state = EXCLUDED.state",
              (json.dumps(state),))


def copy_csv(c, target, data):
    header = data.split(b"\n", 1)[0].decode("utf-8").strip().split(",")
    q = sql.SQL("COPY {} ({}) FROM STDIN (FORMAT csv, HEADER true)").format(
        target, sql.SQL(", ").join(sql.Identifier(h) for h in header))
    with c.cursor() as cur:
        with cur.copy(q) as cp:
            cp.write(data)


def initial_load(c, s3, bucket, size, fmt, tables):
    started = time.time()
    print(f"Initial load: s3://{bucket}/{fmt}/{size}/initial/ -> {len(tables)} tables")
    rows = {}
    with c.transaction():
        # Part files of a table can point at each other, so foreign keys aren't checked row by row during the copy.
        c.execute("SET LOCAL session_replication_role = replica")
        c.execute(sql.SQL("TRUNCATE {} CASCADE").format(sql.SQL(", ").join(sql.Identifier(s, t) for s, t, _, _ in tables)))
        for schema, table, cols, _ in tables:
            files = [k for k in keys(s3, bucket, f"{fmt}/{size}/initial/{table}/") if "/part-" in k]
            for k in files:
                copy_csv(c, sql.Identifier(schema, table), as_csv(s3, bucket, k, fmt, cols))
            rows[table] = c.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(schema, table))).fetchone()[0]
            print(f"  {schema}.{table:<28} {rows[table]:>10,} rows  ({len(files)} files)")
        state = {"size": size, "format": fmt, "rows": sum(rows.values()), "tables": rows, "loaded": now(), "batches": [],
                 "by": "rds_load_from_s3.py"}
        save_state(c, state)
    print(f"  {sum(rows.values()):,} rows in {time.time() - started:.1f} s")
    return state


def apply_batch(c, s3, bucket, size, n, fmt, tables):
    got = {"batch": n, "format": fmt, "inserts": 0, "updates": 0, "deletes": 0}
    ident = sql.Identifier
    with c.transaction():
        for schema, table, cols, _ in tables:   # stage each table's rows in a temporary table
            tmp = ident(f"_delta_{table}")
            c.execute(sql.SQL("CREATE TEMP TABLE {} (LIKE {}) ON COMMIT DROP").format(tmp, ident(schema, table)))
            c.execute(sql.SQL("ALTER TABLE {} ADD COLUMN change_type text, ADD COLUMN change_ts text, "
                              "ADD COLUMN batch_id int, ADD COLUMN _n bigserial").format(tmp))
            for k in [k for k in keys(s3, bucket, f"{fmt}/{size}/delta/batch-{n:04d}/{table}/") if "/part-" in k]:
                copy_csv(c, tmp, as_csv(s3, bucket, k, fmt, cols))
        for schema, table, cols, _ in tables:   # 1. inserts, parent tables first
            cl = sql.SQL(", ").join(ident(x) for x in cols)
            got["inserts"] += c.execute(sql.SQL("INSERT INTO {} ({}) SELECT {} FROM {} WHERE change_type = 'INSERT' ORDER BY _n")
                                        .format(ident(schema, table), cl, cl, ident(f"_delta_{table}"))).rowcount
        for schema, table, cols, pk in tables:   # 2. updates: the last one per row
            rest = [x for x in cols if x not in pk]
            if not rest:
                continue
            got["updates"] += c.execute(sql.SQL(
                "UPDATE {} AS x SET {} FROM (SELECT DISTINCT ON ({}) * FROM {} WHERE change_type = 'UPDATE' ORDER BY {}, _n DESC) AS u "
                "WHERE {}").format(
                ident(schema, table), sql.SQL(", ").join(sql.SQL("{} = u.{}").format(ident(x), ident(x)) for x in rest),
                sql.SQL(", ").join(ident(k) for k in pk), ident(f"_delta_{table}"), sql.SQL(", ").join(ident(k) for k in pk),
                sql.SQL(" AND ").join(sql.SQL("x.{} = u.{}").format(ident(k), ident(k)) for k in pk))).rowcount
        for schema, table, cols, pk in reversed(tables):   # 3. deletes, child tables first
            got["deletes"] += c.execute(sql.SQL("DELETE FROM {} AS x USING {} AS d WHERE d.change_type = 'DELETE' AND {}").format(
                ident(schema, table), ident(f"_delta_{table}"),
                sql.SQL(" AND ").join(sql.SQL("x.{} = d.{}").format(ident(k), ident(k)) for k in pk))).rowcount
        state = load_state(c)
        state["batches"] = state.get("batches", []) + [{**got, "applied": now()}]
        save_state(c, state)
    print(f"  batch {n} ({fmt}): +{got['inserts']:,} inserted, {got['updates']:,} updated, {got['deletes']:,} deleted")
    return got


def main():
    ap = argparse.ArgumentParser(description="Load a company's S3 landing zone into its RDS PostgreSQL tables.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("Examples:")[1])
    ap.add_argument("--company", default=DEFAULT_COMPANY, required=DEFAULT_COMPANY is None,
                    help="company, for example healthcare-amerimed" + (f" (default {DEFAULT_COMPANY})" if DEFAULT_COMPANY else ""))
    ap.add_argument("--size", choices=["small", "medium", "large"],
                    help="initial load to use (default: the one already loaded, else small)")
    ap.add_argument("--format", choices=FORMATS, help="file format to read (default: CSV if it's there, else the next one)")
    ap.add_argument("--reload", action="store_true", help="empty the tables and load the initial load again")
    ap.add_argument("--deltas-only", action="store_true", help="only apply new delta batches")
    ap.add_argument("--status", action="store_true", help="show what's loaded and what's waiting in S3, change nothing")
    ap.add_argument("--host", default=os.environ.get("PGHOST", "localhost"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("PGPORT", "7001")))
    ap.add_argument("--user", default=os.environ.get("PGUSER", "tinitiate"))
    ap.add_argument("--password", default=os.environ.get("PGPASSWORD", "Tinitiate23456"))
    ap.add_argument("--endpoint", default=os.environ.get("AWS_ENDPOINT_URL", "http://localhost:4566"), help="S3 endpoint")
    a = ap.parse_args()

    bucket = f"{a.company}-landing-zone"
    database = a.company.replace("-", "_")
    s3 = s3_client(a.endpoint)
    try:
        s3.head_bucket(Bucket=bucket)
    except ClientError:
        sys.exit(f"No bucket s3://{bucket}. On the Control Tower page: Amazon S3 > Create landing-zone bucket, then an initial load.")
    try:
        c = psycopg.connect(host=a.host, port=a.port, user=a.user, password=a.password, dbname=database, autocommit=True,
                            connect_timeout=10)
    except psycopg.OperationalError as e:
        sys.exit(f"Can't connect to {database} on {a.host}:{a.port}: {e}".strip() +
                 "\nCreate the RDS data model on the Control Tower page first (Amazon RDS > Data model).")
    with c:
        tables = tables_in_order(c)
        state = load_state(c)
        size = a.size or state.get("size") or "small"
        print(f"s3://{bucket} -> {database} on {a.host}:{a.port}")
        if state.get("size"):
            print(f"Loaded now: {state['size']} ({state.get('format')}, {state.get('rows', 0):,} rows), "
                  f"{len(state.get('batches', []))} delta batches applied")
        else:
            print("Loaded now: nothing")
        if a.status:
            for z in ("small", "medium", "large"):
                fmt = initial_format(s3, bucket, z)
                if fmt:
                    print(f"In S3: {z} initial load ({fmt}), {len(s3_batches(s3, bucket, z))} delta batches")
            return

        if not a.deltas_only and (a.reload or state.get("size") != size):
            fmt = a.format if a.format and get_json(s3, bucket, f"{a.format}/{size}/initial/_manifest.json") else \
                initial_format(s3, bucket, size)
            if a.format and fmt != a.format:
                sys.exit(f"No {size} initial load in {a.format} in s3://{bucket}.")
            if not fmt:
                sys.exit(f"No {size} initial load in CSV, zipped CSV, JSON Lines or Parquet in s3://{bucket}. "
                         "Create one on the S3 card first.")
            state = initial_load(c, s3, bucket, size, fmt, tables)
        elif not state.get("size"):
            sys.exit("Nothing loaded yet: run it without --deltas-only first.")

        applied = {b["batch"] for b in state.get("batches", [])}
        todo = [(n, f) for n, f in s3_batches(s3, bucket, state["size"]) if n not in applied]
        if not todo:
            print(f"No new {state['size']} delta batches in S3.")
            return
        print(f"Delta batches: {len(todo)} new")
        for n, fmt in todo:
            if not fmt:
                sys.exit(f"Delta batch {n} is only in XML, which this script doesn't read. Generate batches in CSV.")
            apply_batch(c, s3, bucket, state["size"], n, fmt, tables)
        print("Done.")


if __name__ == "__main__":
    main()
