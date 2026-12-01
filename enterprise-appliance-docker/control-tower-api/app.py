"""AWS Control Tower API: creates each company's RDS, S3, DynamoDB and DocumentDB resources in Floci and loads data."""
import datetime
import io
import json
import os
import re
import shutil
import tempfile
import threading
import time
import uuid
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict
from functools import lru_cache

import boto3
import boto3.dynamodb.types
import psycopg
from botocore.config import Config
from botocore.exceptions import ClientError
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel
from starlette.background import BackgroundTask

from pymongo import DeleteOne, MongoClient, ReplaceOne
from pymongo.errors import PyMongoError

import datasets
import documents
import formats
import jobs
import models
import streaming
import tsql

SITE_BASE = os.environ.get("SITE_BASE", "http://website").rstrip("/")
RDS_INSTANCE = os.environ.get("RDS_INSTANCE_ID", "tinitiate-rds")
RDS_USER = os.environ.get("RDS_MASTER_USERNAME", "tinitiate")
RDS_PASSWORD = os.environ.get("RDS_MASTER_PASSWORD", "Tinitiate23456")
RDS_HOST_PORT = os.environ.get("RDS_HOST_PORT", "7001")
RDS_WAIT_SECONDS = int(os.environ.get("RDS_WAIT_SECONDS", "240"))
DOCDB_CLUSTER = os.environ.get("DOCDB_CLUSTER_ID", "tinitiate-docdb")
DOCDB_USER = os.environ.get("DOCDB_MASTER_USERNAME", "tinitiate")
DOCDB_PASSWORD = os.environ.get("DOCDB_MASTER_PASSWORD", "Tinitiate23456")
DOCDB_HOST_PORT = os.environ.get("DOCDB_HOST_PORT", "27017")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

_cfg = Config(retries={"max_attempts": 3}, s3={"addressing_style": "path"})
s3 = boto3.client("s3", config=_cfg)
rds = boto3.client("rds", config=_cfg)
ddb = boto3.client("dynamodb", config=_cfg)
docdb = boto3.client("docdb", config=_cfg)

app = FastAPI(title="Control Tower API")


# ---------- company data ----------

def _fetch(slug, name):
    url = f"{SITE_BASE}/domains/{slug}/sql/{name}"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return r.read().decode("utf-8-sig")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise HTTPException(404, f"No SQL found for company '{slug}'")
        raise


def _check_slug(slug):
    if not SLUG.match(slug):
        raise HTTPException(400, "Invalid company")


@lru_cache(maxsize=16)
def schema(slug):
    return tsql.parse_schema(_fetch(slug, "schema_solution.sql"))


@lru_cache(maxsize=3)
def company_data(slug):
    return tsql.parse_data(_fetch(slug, "data_setup.sql"), schema(slug))


def _names(slug):
    return {
        "database": slug.replace("-", "_"),
        "bucket": f"{slug}-landing-zone",
    }


def _check_size(size):
    if size not in datasets.TARGETS:
        raise HTTPException(400, f"size must be one of {', '.join(datasets.TARGETS)}")


# ---------- RDS ----------

def _instance():
    try:
        found = rds.describe_db_instances(DBInstanceIdentifier=RDS_INSTANCE)["DBInstances"]
        return next((i for i in found if i.get("DBInstanceIdentifier") == RDS_INSTANCE), None)
    except ClientError as e:
        if e.response["Error"]["Code"] in ("DBInstanceNotFound", "DBInstanceNotFoundFault"):
            return None
        raise


def _connect(inst, dbname):
    ep = inst.get("Endpoint") or {}
    return psycopg.connect(host=ep.get("Address", "floci"), port=ep.get("Port", 5432), user=RDS_USER,
                           password=RDS_PASSWORD, dbname=dbname, connect_timeout=10, autocommit=True)


def _rds_tables(inst, slug):
    """Return the set of company tables found in its database, or None if the database doesn't exist."""
    db = _names(slug)["database"]
    with _connect(inst, "postgres") as c:
        if not c.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db,)).fetchone():
            return None
    with _connect(inst, db) as c:
        rows = c.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = %s",
                         (schema(slug)[0].schema,)).fetchall()
    return {r[0] for r in rows}


def rds_status(slug):
    tables = schema(slug)
    out = {"instance": RDS_INSTANCE, "engine": "postgres", "database": _names(slug)["database"],
           "schema": tables[0].schema, "tables_expected": len(tables), "tables_found": 0,
           "instance_status": None, "endpoint": None, "created": False, "error": None}
    inst = _instance()
    if not inst:
        return out
    out["instance_status"] = inst.get("DBInstanceStatus")
    ep = inst.get("Endpoint") or {}
    if ep:
        out["endpoint"] = f"{ep.get('Address')}:{ep.get('Port')}"
        out["host_endpoint"] = f"localhost:{RDS_HOST_PORT}"
        out["user"] = RDS_USER
    if out["instance_status"] != "available":
        return out
    try:
        found = _rds_tables(inst, slug)
    except psycopg.Error as e:
        out["error"] = f"Can't connect to the RDS instance: {e}".strip()
        return out
    if found is not None:
        expected = {t.snake for t in tables}
        out["tables_found"] = len(expected & found)
        out["created"] = expected <= found
    return out


def _wait_available():
    deadline = time.time() + RDS_WAIT_SECONDS
    while True:
        inst = _instance()
        if inst and inst.get("DBInstanceStatus") == "available":
            return inst
        if time.time() > deadline:
            raise HTTPException(504, "The RDS instance is still starting. Try again in a minute.")
        time.sleep(3)


@app.post("/api/companies/{slug}/rds")
def rds_create(slug: str):
    _check_slug(slug)
    tables = schema(slug)
    if not _instance():
        rds.create_db_instance(
            DBInstanceIdentifier=RDS_INSTANCE, Engine="postgres", DBInstanceClass="db.t3.micro",
            AllocatedStorage=20, MasterUsername=RDS_USER, MasterUserPassword=RDS_PASSWORD)
    inst = _wait_available()
    # The engine container can take a few seconds to accept connections after Floci reports "available".
    for attempt in range(20):
        try:
            found = _rds_tables(inst, slug)
            break
        except psycopg.OperationalError:
            if attempt == 19:
                raise HTTPException(504, "The RDS instance isn't accepting connections yet. Try again in a minute.")
            time.sleep(3)
    expected = {t.snake for t in tables}
    if found is not None and expected <= found:
        raise HTTPException(409, "The data model already exists in RDS.")
    db = _names(slug)["database"]
    if found is None:
        with _connect(inst, "postgres") as c:
            c.execute(f'CREATE DATABASE "{db}"')
    ddl = models.postgres_ddl(tables, slug).replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ")
    with _connect(inst, db) as c:
        with c.transaction():
            c.execute(ddl)
    return rds_status(slug)


@app.get("/api/companies/{slug}/rds/ddl")
def rds_ddl(slug: str):
    _check_slug(slug)
    body = models.postgres_ddl(schema(slug), slug)
    return Response(body, media_type="application/sql", headers=_attachment(f"{slug}-postgres-ddl.sql"))


# ---------- sizes ----------

TARGETS = {
    "s3": datasets.TARGETS,
    "docdb": datasets.TARGETS,
    "dynamodb": {"small": 50, "medium": 500, "large": 5_000},
}
DELTA_MIN = 10
DELTA_MAX = {"s3": 1_000_000, "docdb": 1_000_000, "dynamodb": 5_000}


@lru_cache(maxsize=3)
def model(slug):
    return datasets.Model(schema(slug), company_data(slug))


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _check_records(service, records):
    if not DELTA_MIN <= records <= DELTA_MAX[service]:
        raise HTTPException(400, f"records must be between {DELTA_MIN:,} and {DELTA_MAX[service]:,}")


class InitialRequest(BaseModel):
    size: str


class DataRequest(BaseModel):
    format: str
    size: str


class DeltaRequest(BaseModel):
    records: int
    base_size: str | None = None   # S3 only: which initial load the batch builds on
    formats: list[str] | None = None  # S3: formats to write the batch in (default: all with that initial load).
    #                                   DynamoDB/DocumentDB: formats to also export the batch in, for download.


def _batch_info(number, records, d, **extra):
    return {"batch": number, "records": records, "inserts": d["inserts"], "updates": d["updates"],
            "deletes": d["deletes"], "change_ts": d["change_ts"], "created": _now(), **extra}


def _run_delta(m, state, target, number, records, slug, emit, progress, label, day=None, stream=False):
    """Generate one delta batch. Returns (info fields, state fields to save)."""
    out = datasets.delta(m, target, number, records, state.get("next_ids") or m.first_ids, slug, emit,
                         lambda n: progress(n, records, label), state.get("initial_ids"),
                         datasets.unpack_ids(state.get("deleted")), state.get("spare"), state.get("spare_tx"), day,
                         stream)
    info = {"change_ts": out["change_ts"], "inserts": out["inserts"], "updates": out["updates"],
            "deletes": out["deletes"]}
    saved = {"next_ids": out["next_ids"], "deleted": _merge_deleted(state, out["deleted"]), "spare": out["spare"],
             "spare_tx": out["spare_tx"]}
    return info, saved


def _merge_deleted(state, deleted_now):
    """The state's packed set of deleted IDs, with this batch's deletes added."""
    deleted = datasets.unpack_ids(state.get("deleted"))
    for name, ids in deleted_now.items():
        deleted.setdefault(name, set()).update(ids)
    return datasets.pack_ids(deleted)


# ---------- S3 ----------

def _bucket_exists(bucket):
    try:
        s3.head_bucket(Bucket=bucket)
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] in ("404", "NoSuchBucket", "NotFound"):
            return False
        raise


def _keys(bucket, prefix=""):
    keys = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix):
        keys += [o["Key"] for o in page.get("Contents", [])]
    return keys


def _get_json(bucket, key):
    try:
        return json.loads(s3.get_object(Bucket=bucket, Key=key)["Body"].read())
    except ClientError as e:
        if e.response["Error"]["Code"] in ("NoSuchKey", "404", "NotFound"):
            return None
        raise


def _s3_state(bucket, size):
    return _get_json(bucket, f"_control_tower/{size}/state.json") or {}


def _s3_save_state(bucket, size, state):
    s3.put_object(Bucket=bucket, Key=f"_control_tower/{size}/state.json",
                  Body=json.dumps(state, indent=2).encode(), ContentType="application/json")


class PartSink:
    """Collects emitted rows per table and writes them to S3 as numbered part files in one or more formats."""

    def __init__(self, bucket, prefix, tables, fmts, rows_per_file, delta, put=None):
        self.bucket, self.prefix, self.fmts, self.delta = bucket, prefix, fmts, delta
        self.put = put or (lambda key, body, content_type: s3.put_object(
            Bucket=self.bucket, Key=key, Body=body, ContentType=content_type))
        self.tables = {t.name: t for t in tables}
        self.rows_per_file = rows_per_file
        self.buffers = {t.name: [] for t in tables}
        self.parts = {t.name: 0 for t in tables}
        self.counts = {t.name: 0 for t in tables}
        self.files = {f: [] for f in fmts}

    def emit(self, name, row):
        buf = self.buffers[name]
        buf.append(row)
        if len(buf) >= self.rows_per_file[name]:
            self._flush(name)

    def _flush(self, name):
        t, rows = self.tables[name], self.buffers[name]
        self.parts[name] += 1
        part = f"part-{self.parts[name]:05d}"
        for fmt in self.fmts:
            ext, content_type = formats.FORMATS[fmt]
            if fmt == "zipped":
                body = formats.to_zipped(t, rows, self.delta, name=f"{part}.csv")
            else:
                body = formats.WRITERS[fmt](t, rows, self.delta)
            key = f"{fmt}/{self.prefix}{t.snake}/{part}.{ext}"
            self.put(key, body, content_type)
            self.files[fmt].append({"key": key, "table": t.snake, "rows": len(rows), "bytes": len(body)})
        self.counts[name] += len(rows)
        self.buffers[name] = []

    def close(self, info):
        for name in self.tables:
            if self.buffers[name] or not self.parts[name]:
                self._flush(name)   # every table gets at least one file, even if it's empty
        for fmt in self.fmts:
            manifest = {**info, "format": fmt, "tables": {t.snake: self.counts[n] for n, t in self.tables.items()},
                        "files": self.files[fmt], "file_count": len(self.files[fmt]),
                        "rows": sum(self.counts.values()), "bytes": sum(f["bytes"] for f in self.files[fmt])}
            self.put(f"{fmt}/{self.prefix}_manifest.json", json.dumps(manifest, indent=2).encode(), "application/json")


def _initial_formats(bucket, size, keys=None):
    """{format: manifest summary} for initial loads that finished (or were written before manifests existed)."""
    keys = keys if keys is not None else _keys(bucket)
    out = {}
    for fmt in formats.FORMATS:
        prefix = f"{fmt}/{size}/initial/"
        mine = [k for k in keys if k.startswith(prefix)]
        if prefix + "_manifest.json" in mine:
            m = _get_json(bucket, prefix + "_manifest.json") or {}
            out[fmt] = {"rows": m.get("rows"), "files": m.get("file_count"), "bytes": m.get("bytes")}
        elif mine and not any("/part-" in k for k in mine):
            out[fmt] = {"rows": None, "files": len(mine), "bytes": None}   # earlier one-file-per-table layout
    return out


def s3_status(slug):
    bucket = _names(slug)["bucket"]
    out = {"bucket": bucket, "exists": False, "initial": {s: {} for s in datasets.TARGETS},
           "deltas": {s: [] for s in datasets.TARGETS},
           "layout": "<format>/<size>/initial/<table>/part-NNNNN.<ext> and <format>/<size>/delta/batch-NNNN/<table>/"}
    if not _bucket_exists(bucket):
        return out
    out["exists"] = True
    keys = _keys(bucket)
    for size in datasets.TARGETS:
        out["initial"][size] = _initial_formats(bucket, size, keys)
        out["deltas"][size] = _s3_state(bucket, size).get("batches", [])
    return out


@app.post("/api/companies/{slug}/s3/bucket")
def s3_bucket(slug: str):
    _check_slug(slug)
    schema(slug)  # 404 for unknown companies
    bucket = _names(slug)["bucket"]
    if _bucket_exists(bucket):
        raise HTTPException(409, "The landing-zone bucket already exists.")
    s3.create_bucket(Bucket=bucket)
    _connect_landing(slug)
    return s3_status(slug)


@app.post("/api/companies/{slug}/s3/data")
def s3_data(slug: str, req: DataRequest):
    """Start the initial load for one format and size, split into part files."""
    _check_slug(slug)
    _check_size(req.size)
    if req.format not in formats.FORMATS:
        raise HTTPException(400, f"format must be one of {', '.join(formats.FORMATS)}")
    bucket = _names(slug)["bucket"]
    if not _bucket_exists(bucket):
        raise HTTPException(409, "Create the landing-zone bucket first.")
    if req.format in _initial_formats(bucket, req.size):
        raise HTTPException(409, f"The {req.size} {req.format} initial load already exists.")
    m = model(slug)
    target = TARGETS["s3"][req.size]
    plan = datasets.initial_plan(m, target, datasets.FILES[req.size])

    def work(progress):
        # Remove leftovers of an interrupted run, so the load is all-or-nothing.
        for k in _keys(bucket, f"{req.format}/{req.size}/initial/"):
            s3.delete_object(Bucket=bucket, Key=k)
        sink = PartSink(bucket, f"{req.size}/initial/", m.tables, [req.format], plan["rows_per_file"], delta=False)
        next_ids = datasets.initial(m, target, sink.emit, lambda n: progress(n, plan["total"], "Generating and writing"))
        sink.close({"company": slug, "load": "initial", "size": req.size, "target": target, "created": _now()})
        state = _s3_state(bucket, req.size)
        if "initial_ids" not in state:
            _s3_save_state(bucket, req.size, {**state, "target": target, "initial_ids": next_ids,
                                              "next_ids": state.get("next_ids") or next_ids})
        return {"rows": sum(sink.counts.values()), "files": len(sink.files[req.format])}

    return jobs.start(f"{slug}:s3", slug, f"{req.size.capitalize()} {req.format} initial load", plan["total"], work)


@app.post("/api/companies/{slug}/s3/delta")
def s3_delta(slug: str, req: DeltaRequest):
    """Start the next delta batch for a base size, written in every format that has that initial load."""
    _check_slug(slug)
    base = req.base_size or "small"
    _check_size(base)
    _check_records("s3", req.records)
    bucket = _names(slug)["bucket"]
    if not _bucket_exists(bucket):
        raise HTTPException(409, "Create the landing-zone bucket first.")
    available = list(_initial_formats(bucket, base))
    if not available:
        raise HTTPException(409, f"Create the {base} initial load in at least one format first.")
    if req.formats is not None:
        if not req.formats:
            raise HTTPException(400, "Choose at least one format.")
        missing = [f for f in req.formats if f not in available]
        if missing:
            raise HTTPException(409, f"No {base} initial load in {', '.join(missing)} yet. "
                                     f"Deltas can be written in: {', '.join(available)}.")
    fmts = [f for f in formats.FORMATS if f in (req.formats or available)]
    m = model(slug)
    target = TARGETS["s3"][base]

    def work(progress):
        state = _s3_state(bucket, base)
        number = len(state.get("batches", [])) + 1
        prefix = f"{base}/delta/batch-{number:04d}/"
        sink = PartSink(bucket, prefix, m.tables, fmts, {t.name: datasets.DELTA_ROWS_PER_FILE for t in m.tables},
                        delta=True)
        d, saved = _run_delta(m, state, target, number, req.records, slug, sink.emit, progress,
                              f"Generating batch {number}")
        info = _batch_info(number, req.records, d, formats=fmts)
        sink.close({"company": slug, "load": "delta", "base_size": base, **info})
        info["files"] = sum(len(v) for v in sink.files.values())
        _s3_save_state(bucket, base, {**state, "target": target, **saved,
                                      "batches": state.get("batches", []) + [info]})
        return info

    return jobs.start(f"{slug}:s3", slug, f"Delta batch ({req.records:,} records) for the {base} dataset",
                      req.records, work)


def _s3_delete_keys(bucket, keys, progress=None, done=0, total=None):
    for i in range(0, len(keys), 1000):
        s3.delete_objects(Bucket=bucket, Delete={"Objects": [{"Key": k} for k in keys[i:i + 1000]], "Quiet": True})
        if progress:
            progress(done + min(i + 1000, len(keys)), total, "Deleting files")
    return len(keys)


@app.delete("/api/companies/{slug}/s3/data")
def s3_data_delete(slug: str, size: str = Query(...), format: str = Query(...)):
    """Delete one format's initial load. Deleting the last format of a size also deletes that size's delta batches,
    so the next initial load starts again from batch 1."""
    _check_slug(slug)
    _check_size(size)
    if format not in formats.FORMATS:
        raise HTTPException(400, f"format must be one of {', '.join(formats.FORMATS)}")
    bucket = _names(slug)["bucket"]
    if not _bucket_exists(bucket):
        raise HTTPException(404, "The landing-zone bucket doesn't exist.")
    keys = _keys(bucket)
    have = _initial_formats(bucket, size, keys)
    if format not in have:
        raise HTTPException(404, f"There is no {size} {format} initial load to delete.")
    last = set(have) == {format}

    def work(progress):
        doomed = [k for k in keys if k.startswith(f"{format}/{size}/initial/")]
        if last:   # nothing left to build deltas on: remove every format's delta batches and the saved state
            doomed += [k for k in keys if any(k.startswith(f"{f}/{size}/delta/") for f in formats.FORMATS)]
            doomed += [k for k in keys if k.startswith(f"_control_tower/{size}/")]
        n = _s3_delete_keys(bucket, doomed, progress, total=len(doomed))
        return {"deleted_files": n, "deltas_reset": last}

    return jobs.start(f"{slug}:s3", slug, f"Delete {size} {format} initial load", 1, work)


@app.get("/api/companies/{slug}/s3/download")
def s3_download(slug: str, size: str = Query(...), load: str = Query(...), format: str | None = Query(None),
                batch: int | None = Query(None)):
    _check_slug(slug)
    _check_size(size)
    if load not in ("initial", "delta"):
        raise HTTPException(400, "load must be initial or delta")
    if format and format not in formats.FORMATS:
        raise HTTPException(400, "Unknown format")
    bucket = _names(slug)["bucket"]
    if not _bucket_exists(bucket):
        raise HTTPException(404, "The landing-zone bucket doesn't exist yet.")
    tail = f"{size}/{load}/" + (f"batch-{batch:04d}/" if load == "delta" and batch else "")
    keys = [k for f in ([format] if format else formats.FORMATS) for k in _keys(bucket, f"{f}/{tail}")]
    if not keys:
        raise HTTPException(404, f"No {size} {load} data in the landing zone yet.")
    tmp = tempfile.NamedTemporaryFile(suffix=".zip", delete=False)
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for key in keys:
            body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
            z.writestr(f"{bucket}/{key}", body,
                       compress_type=zipfile.ZIP_STORED if key.endswith((".zip", ".parquet")) else zipfile.ZIP_DEFLATED)
    tmp.close()
    name = "-".join(x for x in (slug, size, load, f"batch-{batch:04d}" if load == "delta" and batch else "",
                                format or "") if x)
    return FileResponse(tmp.name, media_type="application/zip", filename=f"{name}.zip",
                        background=BackgroundTask(os.unlink, tmp.name))


# ---------- shared load state (DynamoDB, DocumentDB) ----------

def _loaded(state, service):
    size = state.get("size")
    return {"size": size, "target": state.get("target"),  # loads from before targets existed have none
            "initial": bool(state.get("initial")), "batches": state.get("batches", [])}


def _base_target(state, service):
    return state.get("target") or TARGETS[service][state["size"]]


def _check_formats(fmts):
    if fmts is None:
        return []
    unknown = [f for f in fmts if f not in formats.FORMATS]
    if unknown:
        raise HTTPException(400, f"Unknown format: {', '.join(unknown)}")
    return [f for f in formats.FORMATS if f in fmts]


# Delta batches applied to DynamoDB or DocumentDB can also be exported as files, kept on the API's volume.
EXPORT_DIR = os.environ.get("EXPORT_DIR", "/data/exports")


def _export_dir(slug, service, number):
    return os.path.join(EXPORT_DIR, slug, service, f"batch-{number:04d}")


def _export_sink(slug, service, number, tables, fmts):
    """A PartSink that writes the batch's files to the export volume, or None if no formats were picked."""
    if not fmts:
        return None
    root = _export_dir(slug, service, number)
    shutil.rmtree(root, ignore_errors=True)   # an earlier batch with this number, from before a reset

    def put(key, body, content_type):
        path = os.path.join(root, *key.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(body)

    return PartSink(None, "", tables, fmts, {t.name: datasets.DELTA_ROWS_PER_FILE for t in tables}, delta=True, put=put)


def _tee(*sinks):
    sinks = [s for s in sinks if s]

    def emit(name, row):
        for s in sinks:
            s.emit(name, row)
    return emit


def _export_download(slug, service, batch):
    _check_slug(slug)
    root = _export_dir(slug, service, batch)
    if not os.path.isdir(root):
        raise HTTPException(404, f"Batch {batch} wasn't exported as files.")
    tmp = tempfile.NamedTemporaryFile(suffix=".zip", delete=False)
    prefix = f"{slug}-{service}-batch-{batch:04d}"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for dirpath, _, files in os.walk(root):
            for name in sorted(files):
                path = os.path.join(dirpath, name)
                arc = prefix + "/" + os.path.relpath(path, root).replace(os.sep, "/")
                z.write(path, arc, compress_type=zipfile.ZIP_STORED if name.endswith((".zip", ".parquet"))
                        else zipfile.ZIP_DEFLATED)
    tmp.close()
    return FileResponse(tmp.name, media_type="application/zip", filename=f"{prefix}.zip",
                        background=BackgroundTask(os.unlink, tmp.name))


# ---------- DynamoDB ----------

def _ddb_existing(names):
    found = set()
    for page in ddb.get_paginator("list_tables").paginate():
        found |= set(page.get("TableNames", [])) & set(names)
    return found


DDB_LOADS_TABLE = os.environ.get("DYNAMODB_LOADS_TABLE", "tinitiate-control-tower-loads")
DDB_ADMIN_URL = os.environ.get("DYNAMODB_ADMIN_URL", "http://localhost:8001").rstrip("/")
DDB_WRITERS = int(os.environ.get("DYNAMODB_WRITERS", "16"))
_ddb_serializer = boto3.dynamodb.types.TypeSerializer()
_ddb_fast = boto3.client("dynamodb", config=Config(retries={"max_attempts": 5}, max_pool_connections=DDB_WRITERS))


def _ddb_request(item, key=None):
    """A PutRequest for item, or a DeleteRequest when key (the key attribute names) is given."""
    if key:
        return {"DeleteRequest": {"Key": {k: _ddb_serializer.serialize(item[k]) for k in key}}}
    return {"PutRequest": {"Item": {k: _ddb_serializer.serialize(v) for k, v in item.items()}}}


def _ddb_put_batch(table, items):
    requests = [it if "PutRequest" in it or "DeleteRequest" in it else _ddb_request(it) for it in items]
    for attempt in range(8):
        left = _ddb_fast.batch_write_item(RequestItems={table: requests}).get("UnprocessedItems", {}).get(table)
        if not left:
            return
        requests = left
        time.sleep(0.2 * (attempt + 1))
    raise HTTPException(503, f"DynamoDB kept throttling writes to {table}. Try the load again.")


def _ddb_put_parallel(table, items):
    """BatchWriteItem in chunks of 25, sent in parallel: much faster than one batch at a time."""
    from concurrent.futures import ThreadPoolExecutor
    chunks = [items[i:i + 25] for i in range(0, len(items), 25)]
    with ThreadPoolExecutor(max_workers=DDB_WRITERS) as pool:
        for f in [pool.submit(_ddb_put_batch, table, c) for c in chunks]:
            f.result()


def _ddb_state(slug):
    try:
        item = ddb.get_item(TableName=DDB_LOADS_TABLE, Key={"company": {"S": slug}}, ConsistentRead=True).get("Item", {})
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceNotFoundException":
            return {}
        raise
    if not item:
        return {}
    state = {"size": item.get("size", {}).get("S"), "initial": item.get("initial", {}).get("S")}
    if "state" in item:
        state.update(json.loads(item["state"]["S"]))
    elif "delta" in item:  # one delta applied before recurring batches existed
        state["batches"] = [{"batch": 1, "size": "legacy", "created": item["delta"]["S"]}]
    return state


def _ddb_save_state(slug, state):
    if DDB_LOADS_TABLE not in _ddb_existing([DDB_LOADS_TABLE]):
        ddb.create_table(TableName=DDB_LOADS_TABLE, BillingMode="PAY_PER_REQUEST",
                         AttributeDefinitions=[{"AttributeName": "company", "AttributeType": "S"}],
                         KeySchema=[{"AttributeName": "company", "KeyType": "HASH"}])
        ddb.get_waiter("table_exists").wait(TableName=DDB_LOADS_TABLE)
    extra = {k: v for k, v in state.items() if k not in ("size", "initial")}
    ddb.put_item(TableName=DDB_LOADS_TABLE, Item={
        "company": {"S": slug}, "size": {"S": state["size"]}, "initial": {"S": state["initial"]},
        "state": {"S": json.dumps(extra)}})


def dynamodb_status(slug):
    defs = models.dynamodb_definitions(schema(slug), slug)
    names = [d["TableName"] for d in defs]
    found = _ddb_existing(names)
    tables = []
    for n in names:
        count = ddb.describe_table(TableName=n)["Table"].get("ItemCount", 0) if n in found else 0
        tables.append({"name": n, "exists": n in found, "items": count})
    return {"tables": tables, "tables_expected": len(names), "tables_found": len(found), "admin_url": DDB_ADMIN_URL,
            "created": len(found) == len(names), "loaded": _loaded(_ddb_state(slug) if found else {}, "dynamodb")}


class _Buffered:
    """Buffers emitted rows per table and hands them to a writer in chunks."""

    def __init__(self, write, size=datasets.CHUNK):
        self.write, self.size, self.buffers, self.count = write, size, {}, 0

    def emit(self, name, row):
        buf = self.buffers.setdefault(name, [])
        buf.append(row)
        self.count += 1
        if len(buf) >= self.size:
            self.write(name, buf)
            self.buffers[name] = []

    def close(self):
        for name, buf in self.buffers.items():
            if buf:
                self.write(name, buf)
        self.buffers = {}


def _ddb_ready(slug):
    tables = schema(slug)
    defs = models.dynamodb_definitions(tables, slug)
    if len(_ddb_existing([d["TableName"] for d in defs])) != len(defs):
        raise HTTPException(409, "Create the DynamoDB data model first.")
    return tables, {t.name: d["TableName"] for t, d in zip(tables, defs)}


def _ddb_delta_writer(tables, slug):
    """Writes delta rows: INSERT and UPDATE rows as puts (a put replaces the item), DELETE rows as deletes."""
    defs = models.dynamodb_definitions(tables, slug)
    by_name = {t.name: t for t in tables}
    names = {t.name: d["TableName"] for t, d in zip(tables, defs)}
    keys = {t.name: [k["AttributeName"] for k in d["KeySchema"]] for t, d in zip(tables, defs)}

    def write(n, rows):
        # Puts first, then deletes: a batch can insert a row and delete it again (an unused master row).
        puts = [_ddb_request(models.dynamodb_item(by_name[n], r)) for r in rows if r.get("change_type") != "DELETE"]
        dels = [_ddb_request(models.dynamodb_item(by_name[n], r), keys[n])
                for r in rows if r.get("change_type") == "DELETE"]
        for requests in (puts, dels):
            if requests:
                _ddb_put_parallel(names[n], requests)
    return write


@app.post("/api/companies/{slug}/dynamodb/initial")
def dynamodb_initial(slug: str, req: InitialRequest):
    _check_slug(slug)
    _check_size(req.size)
    tables, names = _ddb_ready(slug)
    if _ddb_state(slug).get("initial"):
        raise HTTPException(409, "The initial load is already in DynamoDB.")
    m = model(slug)
    target = TARGETS["dynamodb"][req.size]
    by_name = {t.name: t for t in tables}

    def work(progress):
        sink = _Buffered(lambda n, rows: _ddb_put_parallel(names[n], [models.dynamodb_item(by_name[n], r) for r in rows]),
                         size=1000)
        next_ids = datasets.initial(m, target, sink.emit, lambda n: progress(n, target, "Writing items"))
        sink.close()
        _ddb_save_state(slug, {"size": req.size, "target": target, "initial": _now(), "next_ids": next_ids,
                               "initial_ids": next_ids})
        return {"rows": sink.count}

    return jobs.start(f"{slug}:dynamodb", slug, f"DynamoDB {req.size} initial load ({target:,} records)", target, work)


@app.post("/api/companies/{slug}/dynamodb/delta")
def dynamodb_delta(slug: str, req: DeltaRequest):
    _check_slug(slug)
    _check_records("dynamodb", req.records)
    fmts = _check_formats(req.formats)
    tables, names = _ddb_ready(slug)
    if not _ddb_state(slug).get("initial"):
        raise HTTPException(409, "Run the initial load first.")
    m = model(slug)
    by_name = {t.name: t for t in tables}

    def work(progress):
        state = _ddb_state(slug)
        number = len(state.get("batches", [])) + 1
        # PutRequest replaces an item with the same key, so UPDATE rows overwrite the originals.
        sink = _Buffered(_ddb_delta_writer(tables, slug), size=1000)
        export = _export_sink(slug, "dynamodb", number, tables, fmts)
        d, saved = _run_delta(m, state, _base_target(state, "dynamodb"), number, req.records, slug,
                              _tee(sink, export), progress, f"Applying batch {number}")
        sink.close()
        info = _batch_info(number, req.records, d, formats=fmts)
        if export:
            export.close({"company": slug, "service": "dynamodb", "load": "delta", **info})
            info["files"] = sum(len(v) for v in export.files.values())
        _ddb_save_state(slug, {**state, **saved, "batches": state.get("batches", []) + [info]})
        return info

    return jobs.start(f"{slug}:dynamodb", slug, f"DynamoDB delta batch ({req.records:,} records)", req.records, work)


@app.post("/api/companies/{slug}/dynamodb")
def dynamodb_create(slug: str):
    _check_slug(slug)
    defs = models.dynamodb_definitions(schema(slug), slug)
    found = _ddb_existing([d["TableName"] for d in defs])
    if len(found) == len(defs):
        raise HTTPException(409, "The DynamoDB tables already exist.")
    for d in defs:
        if d["TableName"] not in found:
            ddb.create_table(**d)
    return dynamodb_status(slug)


@app.delete("/api/companies/{slug}/dynamodb/data")
def dynamodb_data_delete(slug: str):
    """Empty the tables (drop and recreate them) and forget the initial load and its delta batches."""
    _check_slug(slug)
    tables, names = _ddb_ready(slug)
    defs = models.dynamodb_definitions(tables, slug)

    def work(progress):
        items = 0
        for i, d in enumerate(defs):
            items += ddb.describe_table(TableName=d["TableName"])["Table"].get("ItemCount", 0)
            ddb.delete_table(TableName=d["TableName"])
            ddb.get_waiter("table_not_exists").wait(TableName=d["TableName"])
            ddb.create_table(**d)
            ddb.get_waiter("table_exists").wait(TableName=d["TableName"])
            progress(i + 1, len(defs), "Emptying tables")
        if DDB_LOADS_TABLE in _ddb_existing([DDB_LOADS_TABLE]):
            ddb.delete_item(TableName=DDB_LOADS_TABLE, Key={"company": {"S": slug}})
        shutil.rmtree(os.path.join(EXPORT_DIR, slug, "dynamodb"), ignore_errors=True)
        return {"deleted_items": items}

    return jobs.start(f"{slug}:dynamodb", slug, "Delete DynamoDB data", len(defs), work)


@app.get("/api/companies/{slug}/dynamodb/download")
def dynamodb_download(slug: str, batch: int = Query(...)):
    return _export_download(slug, "dynamodb", batch)


@app.get("/api/companies/{slug}/dynamodb/ddl")
def dynamodb_ddl(slug: str):
    _check_slug(slug)
    defs = models.dynamodb_definitions(schema(slug), slug)
    body = json.dumps({"company": slug, "tables": defs}, indent=2)
    return Response(body, media_type="application/json", headers=_attachment(f"{slug}-dynamodb-ddl.json"))


# ---------- DocumentDB ----------

LOADS_COLLECTION = "_control_tower_loads"


def _cluster():
    try:
        found = docdb.describe_db_clusters(DBClusterIdentifier=DOCDB_CLUSTER)["DBClusters"]
    except ClientError as e:
        if e.response["Error"]["Code"] in ("DBClusterNotFoundFault", "DBClusterNotFound"):
            return None
        raise
    return next((c for c in found if c.get("DBClusterIdentifier") == DOCDB_CLUSTER), None)


def _mongo(cluster):
    return MongoClient(host=cluster.get("Endpoint") or f"floci-aws-docdb-{DOCDB_CLUSTER}", port=cluster.get("Port", 27017),
                       username=DOCDB_USER, password=DOCDB_PASSWORD, directConnection=True,
                       serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)


def _connection_string(database):
    return (f"mongodb://{DOCDB_USER}:<password>@localhost:{DOCDB_HOST_PORT}/{database}"
            "?authSource=admin&directConnection=true")


def _docdb_state(marker):
    state = {k: v for k, v in marker.items() if k != "_id"}
    if "delta" in state and "batches" not in state:  # one delta applied before recurring batches existed
        state["batches"] = [{"batch": 1, "size": "legacy", "created": state.pop("delta")}]
    return state


def docdb_status(slug):
    tables = schema(slug)
    database = _names(slug)["database"]
    out = {"cluster": DOCDB_CLUSTER, "database": database, "cluster_status": None,
           "collections": [{"name": t.snake, "exists": False, "documents": 0} for t in tables],
           "collections_expected": len(tables), "collections_found": 0, "created": False,
           "loaded": _loaded({}, "docdb"), "connection_string": _connection_string(database), "error": None}
    cluster = _cluster()
    if not cluster:
        return out
    out["cluster_status"] = cluster.get("Status")
    if out["cluster_status"] != "available":
        return out
    try:
        with _mongo(cluster) as client:
            db = client[database]
            existing = set(db.list_collection_names())
            for c in out["collections"]:
                if c["name"] in existing:
                    c["exists"] = True
                    c["documents"] = db[c["name"]].estimated_document_count()
            marker = db[LOADS_COLLECTION].find_one({"_id": "loads"}) or {}
    except PyMongoError as e:
        out["error"] = f"Can't connect to DocumentDB: {e}"
        return out
    out["collections_found"] = sum(c["exists"] for c in out["collections"])
    out["created"] = out["collections_found"] == len(tables)
    out["loaded"] = _loaded(_docdb_state(marker), "docdb")
    return out


def _wait_cluster():
    deadline = time.time() + RDS_WAIT_SECONDS
    while True:
        cluster = _cluster()
        if cluster and cluster.get("Status") == "available":
            return cluster
        if time.time() > deadline:
            raise HTTPException(504, "The DocumentDB cluster is still starting. Try again in a minute.")
        time.sleep(3)


def _ready_client(cluster):
    """Floci reports the cluster available a moment before mongod accepts connections."""
    for attempt in range(20):
        client = _mongo(cluster)
        try:
            client.admin.command("ping")
            return client
        except PyMongoError:
            client.close()
            if attempt == 19:
                raise HTTPException(504, "DocumentDB isn't accepting connections yet. Try again in a minute.")
            time.sleep(3)


@app.post("/api/companies/{slug}/docdb")
def docdb_create(slug: str):
    _check_slug(slug)
    tables = schema(slug)
    if not _cluster():
        docdb.create_db_cluster(DBClusterIdentifier=DOCDB_CLUSTER, Engine="docdb",
                                MasterUsername=DOCDB_USER, MasterUserPassword=DOCDB_PASSWORD)
    cluster = _wait_cluster()
    with _ready_client(cluster) as client:
        db = client[_names(slug)["database"]]
        existing = set(db.list_collection_names())
        if all(t.snake in existing for t in tables):
            raise HTTPException(409, "The DocumentDB collections already exist.")
        for t in tables:
            if t.snake not in existing:
                db.create_collection(t.snake, validator=documents.validator(t))
            for name, keys, unique in documents.indexes(t):
                db[t.snake].create_index(keys, name=name, unique=unique)
    return docdb_status(slug)


def _docdb_ready(slug):
    tables = schema(slug)
    cluster = _cluster()
    if not cluster or cluster.get("Status") != "available":
        raise HTTPException(409, "Create the DocumentDB data model first.")
    with _ready_client(cluster) as client:
        db = client[_names(slug)["database"]]
        if not all(t.snake in set(db.list_collection_names()) for t in tables):
            raise HTTPException(409, "Create the DocumentDB data model first.")
        state = _docdb_state(db[LOADS_COLLECTION].find_one({"_id": "loads"}) or {})
    return tables, cluster, state


@app.post("/api/companies/{slug}/docdb/initial")
def docdb_initial(slug: str, req: InitialRequest):
    _check_slug(slug)
    _check_size(req.size)
    tables, cluster, state = _docdb_ready(slug)
    if state.get("initial"):
        raise HTTPException(409, "The initial load is already in DocumentDB.")
    m = model(slug)
    target = TARGETS["docdb"][req.size]
    by_name = {t.name: t for t in tables}

    def work(progress):
        with _ready_client(cluster) as client:
            db = client[_names(slug)["database"]]
            sink = _Buffered(lambda n, rows: db[by_name[n].snake].insert_many(
                [documents.document(by_name[n], r) for r in rows], ordered=False))
            next_ids = datasets.initial(m, target, sink.emit, lambda n: progress(n, target, "Inserting documents"))
            sink.close()
            db[LOADS_COLLECTION].replace_one({"_id": "loads"}, {"_id": "loads", "size": req.size, "target": target,
                                                                 "initial": _now(), "next_ids": next_ids,
                                                                 "initial_ids": next_ids}, upsert=True)
        return {"rows": sink.count}

    return jobs.start(f"{slug}:docdb", slug, f"DocumentDB {req.size} initial load ({target:,} records)", target, work)


@app.post("/api/companies/{slug}/docdb/delta")
def docdb_delta(slug: str, req: DeltaRequest):
    _check_slug(slug)
    _check_records("docdb", req.records)
    fmts = _check_formats(req.formats)
    tables, cluster, state = _docdb_ready(slug)
    if not state.get("initial"):
        raise HTTPException(409, "Run the initial load first.")
    m = model(slug)
    by_name = {t.name: t for t in tables}

    def work(progress):
        with _ready_client(cluster) as client:
            db = client[_names(slug)["database"]]
            st = _docdb_state(db[LOADS_COLLECTION].find_one({"_id": "loads"}) or {})
            number = len(st.get("batches", [])) + 1
            def write(n, rows):
                # Replaces first, then deletes: a batch can insert a row and delete it again (an unused master row).
                docs = [(r.get("change_type"), documents.document(by_name[n], r)) for r in rows]
                puts = [ReplaceOne({"_id": d["_id"]}, d, upsert=True) for k, d in docs if k != "DELETE"]
                dels = [DeleteOne({"_id": d["_id"]}) for k, d in docs if k == "DELETE"]
                for ops in (puts, dels):
                    if ops:
                        db[by_name[n].snake].bulk_write(ops, ordered=False)

            sink = _Buffered(write)
            export = _export_sink(slug, "docdb", number, tables, fmts)
            d, saved = _run_delta(m, st, _base_target(st, "docdb"), number, req.records, slug,
                                  _tee(sink, export), progress, f"Applying batch {number}")
            sink.close()
            info = _batch_info(number, req.records, d, formats=fmts)
            if export:
                export.close({"company": slug, "service": "docdb", "load": "delta", **info})
                info["files"] = sum(len(v) for v in export.files.values())
            db[LOADS_COLLECTION].replace_one(
                {"_id": "loads"}, {**st, "_id": "loads", **saved, "batches": st.get("batches", []) + [info]},
                upsert=True)
        return info

    return jobs.start(f"{slug}:docdb", slug, f"DocumentDB delta batch ({req.records:,} records)", req.records, work)


@app.delete("/api/companies/{slug}/docdb/data")
def docdb_data_delete(slug: str):
    """Delete every document (collections, validators and indexes stay) and forget the loads."""
    _check_slug(slug)
    tables, cluster, _ = _docdb_ready(slug)

    def work(progress):
        docs = 0
        with _ready_client(cluster) as client:
            db = client[_names(slug)["database"]]
            for i, t in enumerate(tables):
                docs += db[t.snake].delete_many({}).deleted_count
                progress(i + 1, len(tables), "Deleting documents")
            db[LOADS_COLLECTION].delete_one({"_id": "loads"})
        shutil.rmtree(os.path.join(EXPORT_DIR, slug, "docdb"), ignore_errors=True)
        return {"deleted_items": docs}

    return jobs.start(f"{slug}:docdb", slug, "Delete DocumentDB data", len(tables), work)


@app.get("/api/companies/{slug}/docdb/download")
def docdb_download(slug: str, batch: int = Query(...)):
    return _export_download(slug, "docdb", batch)


@app.get("/api/companies/{slug}/docdb/ddl")
def docdb_ddl(slug: str):
    _check_slug(slug)
    body = documents.mongosh_script(schema(slug), _names(slug)["database"], slug)
    return Response(body, media_type="application/javascript", headers=_attachment(f"{slug}-documentdb-ddl.js"))


# ---------- real-time streaming: Amazon MSK (Kafka) and Amazon SQS ----------

STREAM_TARGETS = {"small": 200, "medium": 2_000, "large": 10_000}   # snapshot sizes; deltas replay it per micro-batch
STREAM_RATES = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]           # events per second
STREAM_MINUTES = [1, 5, 15, 60, 0]                                   # 0 = until stopped (at most 24 hours)
STREAM_COUNTS = [1, 5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000]   # "publish an exact number" slider steps
STREAM_DESTINATIONS = {"kafka": "Kafka topics", "sqs": "SQS Standard queue", "sqs_fifo": "SQS FIFO queue",
                       "kinesis": "Kinesis data stream"}
STATE_DIR = os.environ.get("STATE_DIR", os.path.join(EXPORT_DIR, "_state"))
_stops = {}   # company -> threading.Event that stops its running stream


def _stream_path(slug):
    return os.path.join(STATE_DIR, slug, "stream.json")


def _stream_state(slug):
    try:
        with open(_stream_path(slug), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def _stream_save(slug, state):
    path = _stream_path(slug)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(state, f)
    os.replace(path + ".tmp", path)


def _stream_public(state):
    keep = ("size", "target", "snapshot", "snapshot_rows", "snapshot_destinations", "batches", "seq", "totals")
    return {**{k: state.get(k) for k in keep}, "runs": state.get("runs", [])[-6:],
            "pending": len(state.get("pending", []))}


def _kafka_specs(slug):
    m = model(slug)
    return streaming.topic_specs(slug, m.tables, set(m.masters))


def kafka_status(slug):
    specs = _kafka_specs(slug)
    out = {"cluster": streaming.MSK_CLUSTER, "cluster_status": None, "bootstrap": None, "bootstrap_host": None,
           "partitions": streaming.PARTITIONS, "created": False, "error": None,
           "ui_url": f"{streaming.KAFKA_UI_URL}/ui/clusters/{streaming.MSK_CLUSTER}/all-topics?q={slug}.",
           "topics": [{"name": s["name"], "table": s["table"], "kind": s["kind"], "exists": False, "messages": 0}
                      for s in specs]}
    try:
        c = streaming.cluster()
        if not c:
            return out
        out["cluster_status"] = c["State"]
        if c["State"] != "ACTIVE":
            return out
        out["bootstrap"], out["bootstrap_host"] = streaming.bootstrap(c)
        have = streaming.existing_topics(out["bootstrap"])
        offsets = streaming.topic_offsets(out["bootstrap"], [s["name"] for s in specs if s["name"] in have])
    except Exception as e:  # noqa: BLE001 - show the problem on the card instead of failing the page
        out["error"] = f"Can't reach Kafka: {e}"
        return out
    for t in out["topics"]:
        t["exists"] = t["name"] in have
        t["messages"] = offsets.get(t["name"], 0)
    out["created"] = all(t["exists"] for t in out["topics"])
    return out


def sqs_status(slug):
    bucket = _names(slug)["bucket"]
    out = {"queues": [], "created": False, "error": None,
           "landing": {"bucket": bucket, "bucket_exists": False, "connected": False}}
    try:
        out["queues"] = streaming.queue_status(slug)
        out["created"] = all(q["exists"] for q in out["queues"])
        out["landing"]["bucket_exists"] = _bucket_exists(bucket)
        landing = next(q for q in out["queues"] if q["kind"] == "s3-events")
        if landing["exists"] and out["landing"]["bucket_exists"]:
            out["landing"]["connected"] = streaming.landing_connected(bucket, streaming._arn(landing["url"]))
    except Exception as e:  # noqa: BLE001
        out["error"] = f"Can't reach SQS: {e}"
    return out


def _archive_path(slug):
    return os.path.join(STATE_DIR, slug, "archive.json")


def _archive_state(slug):
    try:
        with open(_archive_path(slug), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def archive_status(slug, kafka):
    bucket = _names(slug)["bucket"]
    st = _archive_state(slug)
    out = {"bucket": bucket, "bucket_exists": False, "prefix": f"{streaming.ARCHIVE_PREFIX}/", "files": 0, "bytes": 0,
           "by_format": {}, "formats": _archive_formats(st), "all_formats": list(streaming.ARCHIVE_FORMATS),
           "records": st.get("records", 0), "runs": st.get("runs", [])[-5:], "lag": None,
           "group": streaming.archive_group(slug), "error": None}
    try:
        out["bucket_exists"] = _bucket_exists(bucket)
        if out["bucket_exists"]:
            out["by_format"] = streaming.archive_listing(bucket)
            out["files"] = sum(f["files"] for f in out["by_format"].values())
            out["bytes"] = sum(f["bytes"] for f in out["by_format"].values())
        if kafka.get("created"):
            out["lag"] = streaming.group_lag(kafka["bootstrap"], [t["name"] for t in kafka["topics"]], out["group"])
    except Exception as e:  # noqa: BLE001
        out["error"] = f"Can't read the archive: {e}"
    sq = st.get("sqs", {})
    queue = _sqs_archive_queue(slug, st)
    out["sqs"] = {"prefix": f"{streaming.SQS_ARCHIVE_PREFIX}/", "queue": queue, "queues": _sqs_archive_queues(slug),
                  "records": sq.get("records", 0), "runs": sq.get("runs", [])[-5:], "by_queue": {}, "files": 0,
                  "bytes": 0, "waiting": None, "queue_exists": False}
    try:
        if out["bucket_exists"]:
            out["sqs"]["by_queue"] = streaming.sqs_archive_listing(bucket)
            mine = out["sqs"]["by_queue"].values()
            out["sqs"]["files"] = sum(f["files"] for q in mine for f in q.values())
            out["sqs"]["bytes"] = sum(f["bytes"] for q in mine for f in q.values())
        url = streaming.queue_url(queue)
        if url:
            out["sqs"]["queue_exists"] = True
            out["sqs"]["waiting"] = streaming._counts(url)[0]
    except Exception as e:  # noqa: BLE001
        out["error"] = f"Can't read the SQS archive: {e}"
    try:
        out["kinesis"] = _kinesis_archive_status(slug, st, out["bucket_exists"])
    except Exception as e:  # noqa: BLE001
        out["kinesis"] = {"prefix": f"{streaming.KINESIS_ARCHIVE_PREFIX}/", "records": 0, "runs": [], "by_format": {},
                          "files": 0, "bytes": 0, "lag": None, "stream_exists": False}
        out["error"] = f"Can't read the Kinesis archive: {e}"
    return out


def _kinesis_archive_status(slug, st, bucket_exists):
    kn = st.get("kinesis", {})
    out = {"prefix": f"{streaming.KINESIS_ARCHIVE_PREFIX}/", "records": kn.get("records", 0), "runs": kn.get("runs", [])[-5:],
           "by_format": {}, "files": 0, "bytes": 0, "lag": None, "stream_exists": False}
    if bucket_exists:
        listing = streaming.archive_listing(_names(slug)["bucket"], streaming.KINESIS_ARCHIVE_PREFIX)
        out["by_format"] = listing
        out["files"] = sum(f["files"] for f in listing.values())
        out["bytes"] = sum(f["bytes"] for f in listing.values())
    name = streaming.kinesis_name(slug)
    summary = streaming.kinesis_summary(name)
    if summary and summary["StreamStatus"] == "ACTIVE":
        out["stream_exists"] = True
        out["lag"] = streaming.kinesis_lag(name, kn.get("checkpoints", {}))
    return out


def _sqs_archive_queues(slug):
    return [f"{slug}-changes", f"{slug}-changes.fifo"]


def _sqs_archive_queue(slug, st):
    q = st.get("sqs", {}).get("queue")
    return q if q in _sqs_archive_queues(slug) else f"{slug}-changes"


_archive_locks = defaultdict(threading.Lock)


def _archive_formats(st):
    return [f for f in streaming.ARCHIVE_FORMATS if f in st.get("formats", ["json"])]


def _archive_save(slug, st):
    os.makedirs(os.path.dirname(_archive_path(slug)), exist_ok=True)
    with open(_archive_path(slug), "w", encoding="utf-8") as f:
        json.dump(st, f)


def _archive(slug, progress=None):
    """Run one archive pass (Kafka -> S3) and record it. Returns the run, or None if another pass is running."""
    lock = _archive_locks[slug]
    if not lock.acquire(blocking=False):
        return None
    try:
        bucket = _names(slug)["bucket"]
        url = streaming.queue_url(f"{slug}-landing-events")
        if url:   # landing zones connected before the archive existed: add the stream/ folder to the S3 events
            streaming.connect_landing(bucket, url, only_if_missing=True)
        started = time.time()
        st = _archive_state(slug)
        fmts = _archive_formats(st)
        r = streaming.archive_to_s3(_kafka_internal(), [s["name"] for s in _kafka_specs(slug)],
                                    streaming.archive_group(slug), bucket, {t.snake: t for t in model(slug).tables},
                                    fmts, progress)
        st["records"] = st.get("records", 0) + r["records"]
        run = {"at": _now(), "seconds": round(time.time() - started, 1), "formats": fmts, **{k: r[k] for k in (
            "records", "files", "bytes", "tombstones_skipped", "lag")}}
        if r["records"] or r["tombstones_skipped"]:
            st["runs"] = (st.get("runs", []) + [run])[-20:]
        _archive_save(slug, st)
        return {**run, "keys": r["keys"]}
    finally:
        lock.release()


def _sqs_archive(slug, progress=None):
    """Run one SQS -> S3 pass on the chosen change queue and record it. None if another pass is running."""
    lock = _archive_locks[slug + ":sqs"]
    if not lock.acquire(blocking=False):
        return None
    try:
        bucket = _names(slug)["bucket"]
        st = _archive_state(slug)
        queue = _sqs_archive_queue(slug, st)
        url = streaming.queue_url(queue)
        if not url:
            raise HTTPException(409, "Create the SQS queues first.")
        landing = streaming.queue_url(f"{slug}-landing-events")
        if landing:   # add the sqs/ folder to the S3 events if it isn't there yet
            streaming.connect_landing(bucket, landing, only_if_missing=True)
        fmts = _archive_formats(st)
        started = time.time()
        r = streaming.archive_queue_to_s3(url, queue, bucket, {t.snake: t for t in model(slug).tables}, fmts,
                                          progress)
        with _archive_locks[slug]:   # the Kafka archive writes the same state file
            st = _archive_state(slug)
            sq = st.setdefault("sqs", {})
            sq["records"] = sq.get("records", 0) + r["records"]
            run = {"at": _now(), "seconds": round(time.time() - started, 1), "queue": queue, "formats": fmts,
                   **{k: r[k] for k in ("records", "files", "bytes", "left_in_queue", "waiting")}}
            if r["records"] or r["left_in_queue"]:
                sq["runs"] = (sq.get("runs", []) + [run])[-20:]
            _archive_save(slug, st)
        return {**run, "keys": r["keys"], "sqs_archive": True}
    finally:
        lock.release()


def _check_sqs_archive(slug):
    if not _bucket_exists(_names(slug)["bucket"]):
        raise HTTPException(409, "Create the S3 landing-zone bucket first (S3 card).")
    if not streaming.queue_url(_sqs_archive_queue(slug, _archive_state(slug))):
        raise HTTPException(409, "Create the SQS queues first.")


@app.post("/api/companies/{slug}/stream/sqs-archive")
def stream_sqs_archive(slug: str):
    """Archive the chosen SQS change queue to S3: receive, write files, delete. This empties the queue."""
    _check_slug(slug)
    _check_sqs_archive(slug)

    def work(progress):
        r = _sqs_archive(slug, lambda n: progress(n, None, "Receiving, writing and deleting messages"))
        if r is None:
            raise HTTPException(409, "An SQS archive run is already going (the stream archives every minute).")
        return r

    waiting = streaming._counts(streaming.queue_url(_sqs_archive_queue(slug, _archive_state(slug))))[0]
    return jobs.start(f"{slug}:sqsarchive", slug, "Archive SQS to S3", max(1, waiting), work)


@app.delete("/api/companies/{slug}/stream/sqs-archive")
def stream_sqs_archive_delete(slug: str):
    """Delete the SQS archive files. The archived messages were deleted from SQS, so they can't be archived again."""
    _check_slug(slug)
    bucket = _names(slug)["bucket"]

    def work(progress):
        with _archive_locks[slug + ":sqs"]:
            n = streaming.delete_archive(bucket, streaming.SQS_ARCHIVE_PREFIX) if _bucket_exists(bucket) else 0
            with _archive_locks[slug]:
                st = _archive_state(slug)
                st["sqs"] = {"queue": _sqs_archive_queue(slug, st)}
                _archive_save(slug, st)
        return {"deleted_files": n, "deltas_reset": False}

    return jobs.start(f"{slug}:sqsarchive", slug, "Delete SQS archive", 1, work)


def _check_archive(slug):
    if not _bucket_exists(_names(slug)["bucket"]):
        raise HTTPException(409, "Create the S3 landing-zone bucket first (S3 card).")
    topics = [s["name"] for s in _kafka_specs(slug)]
    if not set(topics) <= streaming.existing_topics(_kafka_internal()):
        raise HTTPException(409, "Create the Kafka topics first.")


@app.post("/api/companies/{slug}/stream/archive")
def stream_archive(slug: str):
    """Archive everything in the company's Kafka topics that isn't archived yet to S3, as JSON Lines files."""
    _check_slug(slug)
    _check_archive(slug)

    def work(progress):
        r = _archive(slug, lambda n, total: progress(n, total, "Writing files to S3"))
        if r is None:
            raise HTTPException(409, "An archive run is already going (the stream archives every minute).")
        return r

    return jobs.start(f"{slug}:archive", slug, "Archive Kafka to S3", 1, work)


class ArchiveSettings(BaseModel):
    formats: list[str] | None = None
    sqs_queue: str | None = None


@app.put("/api/companies/{slug}/stream/archive/settings")
def stream_archive_settings(slug: str, req: ArchiveSettings):
    """Archive settings, for the Kafka and SQS archives: the formats written from now on (json, csv, parquet) and
    which SQS change queue the SQS archive reads."""
    _check_slug(slug)
    if req.formats is not None:
        unknown = [f for f in req.formats if f not in streaming.ARCHIVE_FORMATS]
        if unknown or not req.formats:
            raise HTTPException(400, f"Pick one or more of: {', '.join(streaming.ARCHIVE_FORMATS)}")
    if req.sqs_queue is not None and req.sqs_queue not in _sqs_archive_queues(slug):
        raise HTTPException(400, f"sqs_queue must be one of {', '.join(_sqs_archive_queues(slug))}")
    with _archive_locks[slug]:
        st = _archive_state(slug)
        if req.formats is not None:
            st["formats"] = [f for f in streaming.ARCHIVE_FORMATS if f in req.formats]
        if req.sqs_queue is not None:
            st.setdefault("sqs", {})["queue"] = req.sqs_queue
        _archive_save(slug, st)
    return {"formats": _archive_formats(st), "sqs_queue": _sqs_archive_queue(slug, st)}


@app.delete("/api/companies/{slug}/stream/archive")
def stream_archive_delete(slug: str):
    """Delete the archive files and reset the archive's consumer group, so the next run archives everything still
    in Kafka again (for example in newly picked formats). The format choice is kept."""
    _check_slug(slug)
    bucket = _names(slug)["bucket"]

    def work(progress):
        with _archive_locks[slug]:
            n = streaming.delete_archive(bucket) if _bucket_exists(bucket) else 0
            c = streaming.cluster()
            if c and c["State"] == "ACTIVE":
                streaming.reset_group(streaming.bootstrap(c)[0], streaming.archive_group(slug))
            st = _archive_state(slug)
            _archive_save(slug, {"formats": _archive_formats(st), "sqs": st.get("sqs", {}),
                                 "kinesis": st.get("kinesis", {})})
        return {"deleted_files": n, "deltas_reset": False}

    return jobs.start(f"{slug}:archive", slug, "Delete S3 stream archive", 1, work)


@app.get("/api/companies/{slug}/stream/archive/download")
def stream_archive_download(slug: str, source: str = Query("kafka")):
    """The Kafka archive (stream/) or, with source=sqs, the SQS archive (sqs/) as a .zip."""
    _check_slug(slug)
    if source not in ("kafka", "sqs", "kinesis"):
        raise HTTPException(400, "source must be kafka, sqs or kinesis")
    bucket = _names(slug)["bucket"]
    if not _bucket_exists(bucket):
        raise HTTPException(404, "The landing-zone bucket doesn't exist yet.")
    prefix = {"kafka": streaming.ARCHIVE_PREFIX, "sqs": streaming.SQS_ARCHIVE_PREFIX,
              "kinesis": streaming.KINESIS_ARCHIVE_PREFIX}[source]
    keys = _keys(bucket, f"{prefix}/")
    if not keys:
        raise HTTPException(404, "Nothing archived yet.")
    tmp = tempfile.NamedTemporaryFile(suffix=".zip", delete=False)
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for key in keys:
            z.writestr(f"{bucket}/{key}", s3.get_object(Bucket=bucket, Key=key)["Body"].read())
    tmp.close()
    return FileResponse(tmp.name, media_type="application/zip", filename=f"{slug}-{source}-archive.zip",
                        background=BackgroundTask(os.unlink, tmp.name))


def streaming_status(slug):
    kafka = kafka_status(slug)
    return {"kafka": kafka, "sqs": sqs_status(slug), "kinesis": kinesis_status(slug),
            "stream": _stream_public(_stream_state(slug)),
            "archive": archive_status(slug, kafka),
            "targets": STREAM_TARGETS, "rates": STREAM_RATES, "minutes": STREAM_MINUTES, "counts": STREAM_COUNTS,
            "destinations": STREAM_DESTINATIONS}


def _kafka_internal():
    c = streaming.cluster()
    if not c or c["State"] != "ACTIVE":
        raise HTTPException(409, "Create the Kafka topics first.")
    return streaming.bootstrap(c)[0]


def _connect_landing(slug):
    """Send S3 events from the landing zone to the company's landing-events queue, when both exist."""
    bucket = _names(slug)["bucket"]
    url = streaming.queue_url(f"{slug}-landing-events")
    if url and _bucket_exists(bucket):
        streaming.connect_landing(bucket, url)
        return True
    return False


@app.post("/api/companies/{slug}/kafka")
def kafka_create(slug: str):
    """Start the shared MSK cluster if needed, then create the company's topics."""
    _check_slug(slug)
    specs = _kafka_specs(slug)
    if not streaming.cluster():
        streaming.create_cluster()
    try:
        c = streaming.wait_cluster()
    except streaming.NotReady as e:
        raise HTTPException(504, str(e))
    internal = streaming.bootstrap(c)[0]
    for attempt in range(20):   # the broker can take a moment to accept connections
        try:
            have = streaming.existing_topics(internal)
            break
        except Exception:  # noqa: BLE001
            if attempt == 19:
                raise HTTPException(504, "Kafka isn't accepting connections yet. Try again in a minute.")
            time.sleep(2)
    if all(s["name"] in have for s in specs):
        raise HTTPException(409, "The Kafka topics already exist.")
    streaming.create_topics(internal, specs)
    return kafka_status(slug)


@app.post("/api/companies/{slug}/sqs")
def sqs_create(slug: str):
    """Create the Standard and FIFO change queues, the landing-events queue and their dead-letter queues."""
    _check_slug(slug)
    schema(slug)
    if all(q["exists"] for q in streaming.queue_status(slug)):
        raise HTTPException(409, "The SQS queues already exist.")
    streaming.create_queues(slug)
    _connect_landing(slug)
    return sqs_status(slug)


class SnapshotRequest(BaseModel):
    size: str
    destinations: list[str]


class StreamRequest(BaseModel):
    rate: int
    minutes: int
    destinations: list[str]
    archive: bool = False       # also archive Kafka to S3 every minute while streaming, and at the end
    sqs_archive: bool = False   # also archive the chosen SQS change queue to S3 every minute, and at the end
    kinesis_archive: bool = False   # also archive the Kinesis stream to S3 every minute (Firehose-style), and at the end
    events: int = 0             # > 0: publish exactly this many changes, then stop ("minutes" is then ignored)


STREAM_MAX_EVENTS = 100_000
OP_KINDS = {"c": "INSERT", "u": "UPDATE", "d": "DELETE"}


def _check_destinations(slug, dests):
    if not dests:
        raise HTTPException(400, "Choose at least one destination.")
    unknown = [d for d in dests if d not in STREAM_DESTINATIONS]
    if unknown:
        raise HTTPException(400, f"Unknown destination: {', '.join(unknown)}")
    if "kafka" in dests:
        have = streaming.existing_topics(_kafka_internal())
        if not all(s["name"] in have for s in _kafka_specs(slug)):
            raise HTTPException(409, "Create the Kafka topics first.")
    for d, name in (("sqs", f"{slug}-changes"), ("sqs_fifo", f"{slug}-changes.fifo")):
        if d in dests and not streaming.queue_url(name):
            raise HTTPException(409, "Create the SQS queues first.")
    if "kinesis" in dests:
        s = streaming.kinesis_summary(streaming.kinesis_name(slug))
        if not s or s["StreamStatus"] != "ACTIVE":
            raise HTTPException(409, "Create the Kinesis data stream first.")
    return [d for d in STREAM_DESTINATIONS if d in dests]


def _sinks(slug, dests, run_id):
    sinks = {}
    if "kafka" in dests:
        sinks["kafka"] = streaming.KafkaSink(_kafka_internal(), slug)
    if "sqs" in dests:
        sinks["sqs"] = streaming.SqsSink(streaming.queue_url(f"{slug}-changes"), False, run_id)
    if "sqs_fifo" in dests:
        sinks["sqs_fifo"] = streaming.SqsSink(streaming.queue_url(f"{slug}-changes.fifo"), True, run_id)
    if "kinesis" in dests:
        sinks["kinesis"] = streaming.KinesisSink(streaming.kinesis_name(slug))
    return sinks


def _close(sinks):
    for s in sinks.values():
        if isinstance(s, streaming.SqsSink):
            s.close()
        else:
            s.flush()


@app.post("/api/companies/{slug}/stream/snapshot")
def stream_snapshot(slug: str, req: SnapshotRequest):
    """Publish the initial rows (op "r"), like a CDC tool's first snapshot. Changes then stream on top of it."""
    _check_slug(slug)
    if req.size not in STREAM_TARGETS:
        raise HTTPException(400, f"size must be one of {', '.join(STREAM_TARGETS)}")
    dests = _check_destinations(slug, req.destinations)
    if _stream_state(slug).get("snapshot"):
        raise HTTPException(409, "The snapshot is already published. Reset the stream to start again.")
    m = model(slug)
    target = STREAM_TARGETS[req.size]

    def work(progress):
        run_id = uuid.uuid4().hex[:8]
        env = streaming.Envelope(slug, _names(slug)["database"], m.tables)
        sinks = _sinks(slug, dests, run_id)
        seq = 0

        def emit(name, row):
            nonlocal seq
            seq += 1
            t, k, v = env.build(name, row, "SNAPSHOT", seq, 0)
            for s in sinks.values():
                s.send(t, k, v)

        next_ids = datasets.initial(m, target, emit, lambda n: progress(n, target, "Publishing snapshot"))
        _close(sinks)
        _stream_save(slug, {"size": req.size, "target": target, "run_id": run_id, "snapshot": _now(),
                            "snapshot_rows": seq, "snapshot_destinations": dests, "next_ids": next_ids,
                            "initial_ids": next_ids, "batches": 0, "seq": seq,
                            "totals": {"events": 0, "inserts": 0, "updates": 0, "deletes": 0}, "runs": [],
                            "kinesis_records": sinks["kinesis"].sent if "kinesis" in sinks else 0})
        return {"rows": seq}

    return jobs.start(f"{slug}:stream", slug, f"{req.size.capitalize()} snapshot ({target:,} records)", target, work)


@app.post("/api/companies/{slug}/stream/start")
def stream_start(slug: str, req: StreamRequest):
    """Stream inserts, updates and deletes at a steady rate until the time is up or the stream is stopped."""
    _check_slug(slug)
    if req.rate not in STREAM_RATES:
        raise HTTPException(400, f"rate must be one of {STREAM_RATES}")
    limit = req.events
    if limit and not 1 <= limit <= STREAM_MAX_EVENTS:
        raise HTTPException(400, f"events must be between 1 and {STREAM_MAX_EVENTS:,}")
    if not limit and req.minutes not in STREAM_MINUTES:
        raise HTTPException(400, f"minutes must be one of {STREAM_MINUTES}")
    dests = _check_destinations(slug, req.destinations)
    if not _stream_state(slug).get("snapshot"):
        raise HTTPException(409, "Publish the snapshot first.")
    if req.archive:
        if "kafka" not in dests:
            raise HTTPException(400, "The archive reads from Kafka: tick Kafka topics too.")
        _check_archive(slug)
    if req.sqs_archive:
        queue = _sqs_archive_queue(slug, _archive_state(slug))
        if ("sqs_fifo" if queue.endswith(".fifo") else "sqs") not in dests:
            raise HTTPException(400, f"The SQS archive reads {queue}: tick that queue too.")
        _check_sqs_archive(slug)
    if req.kinesis_archive:
        if "kinesis" not in dests:
            raise HTTPException(400, "The Kinesis archive reads the Kinesis data stream: tick it too.")
        _check_kinesis_archive(slug)
    m = model(slug)
    order = {n: i for i, n in enumerate(m.tables_in_order())}
    seconds = (0 if limit else req.minutes * 60) or 24 * 3600
    stop = threading.Event()

    def sort_key(item):   # inserts parent-first, then updates, then deletes child-first
        name, row = item
        kind = row["change_type"]
        return (0, order[name]) if kind == "INSERT" else (1, 0) if kind == "UPDATE" else (2, -order[name])

    def work(progress):
        state = _stream_state(slug)
        env = streaming.Envelope(slug, _names(slug)["database"], m.tables)
        sinks = _sinks(slug, dests, state["run_id"])
        counts = {"INSERT": 0, "UPDATE": 0, "DELETE": 0}
        sent, seq = 0, state.get("seq", 0)
        t0 = time.time()
        run = {"started": _now(), "rate": req.rate, "minutes": 0 if limit else req.minutes, "destinations": dests,
               "archive": req.archive, "sqs_archive": req.sqs_archive, "kinesis_archive": req.kinesis_archive}
        if limit:
            run["requested"] = limit
        last_archive = time.time()
        kinesis_base = state.get("kinesis_records", 0)
        # Changes held back by an earlier "publish N": the rest of a micro-batch, already numbered. They go first,
        # so the order (inserts parent-first, deletes child-first) is exactly as if the batch had been sent whole.
        pending = [tuple(x) for x in state.pop("pending", [])]
        total = limit or (req.rate * seconds if req.minutes else 0)

        def label():
            elapsed = max(time.time() - t0, 0.001)
            return f"{sent:,} events, {sent / elapsed:,.1f}/s"

        def deliver(item):
            nonlocal sent
            # Pace to the rate. Once stopped (or out of time), a timed stream sends the rest of its batch right
            # away, so consumers never see half a batch.
            while not stop.is_set() and time.time() - t0 < seconds and sent >= (time.time() - t0) * req.rate:
                for s in sinks.values():
                    if hasattr(s, "drain_if_stale"):
                        s.drain_if_stale()
                time.sleep(min(0.05, 1 / req.rate))
            name, k, v = item
            v["ts_ms"] = int(time.time() * 1000)
            for s in sinks.values():
                s.send(env.tables[name], k, v)
            sent += 1
            counts[OP_KINDS[v["op"]]] += 1
            if sent % 10 == 0 or req.rate < 20 or sent == limit:
                progress(sent, total, label())

        def send_all(items):
            """Send items; with a limit, stop at it (or at Stop). What isn't sent, even after an error, stays in
            `pending` and is saved, so the next run sends it first."""
            nonlocal pending
            pending = list(items)
            while pending:
                if limit and (sent >= limit or stop.is_set()):
                    return
                deliver(pending[0])
                pending.pop(0)

        def more():
            return (sent < limit and not stop.is_set()) if limit else (not stop.is_set() and time.time() - t0 < seconds)

        try:
            send_all(pending)
            while not pending and more():
                number = state.get("batches", 0) + 1
                rows = []
                # Micro-batches of about 2 seconds of events (at least 50, at most a tenth of the snapshot), so
                # updates and deletes keep finding rows: about 70% inserts, 20% updates, 10% deletes. With an exact
                # number, no bigger than what's still wanted, so even a few changes are a mix (each batch has at
                # least ~15 events, as the delta always includes some updates and deletes).
                size = max(50, min(req.rate * 2, state["target"] // 10))
                if limit:
                    size = min(size, limit - sent)
                d, saved = _run_delta(m, state, state["target"], number, size, slug,
                                      lambda n, r: rows.append((n, r)), lambda *a: None, "",
                                      day=datetime.date.today(), stream=True)
                rows.sort(key=sort_key)
                items = []
                for name, row in rows:
                    seq += 1
                    t, k, v = env.build(name, row, row["change_type"], seq, number)
                    items.append((name, k, v))
                state.update(saved)
                state["batches"], state["seq"] = number, seq
                send_all(items)
                for s in sinks.values():
                    s.flush()
                if "kinesis" in sinks:
                    state["kinesis_records"] = kinesis_base + sinks["kinesis"].sent
                state["pending"] = [list(x) for x in pending]
                _stream_save(slug, state)
                if (req.archive or req.sqs_archive or req.kinesis_archive) and time.time() - last_archive >= 60:
                    if req.archive:
                        _archive(slug)
                    if req.sqs_archive:
                        _sqs_archive(slug)
                    if req.kinesis_archive:
                        _kinesis_archive(slug)
                    last_archive = time.time()
        finally:
            _close(sinks)
            if "kinesis" in sinks:
                state["kinesis_records"] = kinesis_base + sinks["kinesis"].sent
            for wanted, fn in ((req.archive, _archive), (req.sqs_archive, _sqs_archive),
                               (req.kinesis_archive, _kinesis_archive)):
                if wanted:
                    try:
                        fn(slug)
                    except Exception:  # noqa: BLE001 - the stream itself went fine; "Archive now" can retry
                        pass
            _stops.pop(slug, None)
            elapsed = time.time() - t0
            run.update({"ended": _now(), "seconds": round(elapsed, 1), "events": sent, "inserts": counts["INSERT"],
                        "updates": counts["UPDATE"], "deletes": counts["DELETE"],
                        "actual_rate": round(sent / elapsed, 1) if elapsed else 0, "stopped": stop.is_set()})
            totals = state.setdefault("totals", {"events": 0, "inserts": 0, "updates": 0, "deletes": 0})
            for k in totals:
                totals[k] += run[k]
            state["runs"] = (state.get("runs", []) + [run])[-20:]
            state["pending"] = [list(x) for x in pending]
            _stream_save(slug, state)
        return run

    if limit:
        title = f"Publish {limit:,} change{'s' if limit != 1 else ''} at {req.rate:,}/s"
    else:
        title = f"Stream at {req.rate:,}/s ({f'{req.minutes} min' if req.minutes else 'until stopped'})"
    job = jobs.start(f"{slug}:stream", slug, title, limit or (req.rate * seconds if req.minutes else 0), work)
    _stops[slug] = stop
    return job


@app.post("/api/companies/{slug}/stream/stop")
def stream_stop(slug: str):
    _check_slug(slug)
    stop = _stops.get(slug)
    if not stop:
        raise HTTPException(409, "No stream is running.")
    stop.set()
    return {"stopping": True}


@app.delete("/api/companies/{slug}/stream")
def stream_reset(slug: str):
    """Empty the topics (delete and recreate them) and the queues, delete the S3 archive and the demo consumer
    groups (their offsets would point past the new, empty topics), and forget the snapshot and its changes."""
    _check_slug(slug)
    specs = _kafka_specs(slug)

    def work(progress):
        c = streaming.cluster()
        if c and c["State"] == "ACTIVE":
            internal = streaming.bootstrap(c)[0]
            have = streaming.existing_topics(internal)
            mine = [s for s in specs if s["name"] in have]
            streaming.delete_topics(internal, [s["name"] for s in mine])
            streaming.create_topics(internal, mine)
            for group in (streaming.sample_group(slug), streaming.archive_group(slug)):
                streaming.reset_group(internal, group)
        progress(1, 2, "Emptying queues, the Kinesis stream and the archives")
        streaming.purge_queues(slug)
        if streaming.kinesis_summary(streaming.kinesis_name(slug)):
            streaming.recreate_kinesis(streaming.kinesis_name(slug))
        streaming.reset_kinesis_consumer(streaming.kcl_table(slug))
        bucket = _names(slug)["bucket"]
        if _bucket_exists(bucket):
            for prefix in (streaming.ARCHIVE_PREFIX, streaming.SQS_ARCHIVE_PREFIX, streaming.KINESIS_ARCHIVE_PREFIX):
                streaming.delete_archive(bucket, prefix)
        try:
            os.remove(_stream_path(slug))
        except FileNotFoundError:
            pass
        if os.path.exists(_archive_path(slug)):   # keep only the settings: formats and the SQS queue
            st = _archive_state(slug)
            _archive_save(slug, {"formats": _archive_formats(st), "sqs": {"queue": _sqs_archive_queue(slug, st)}})
        return {"reset": True}

    return jobs.start(f"{slug}:stream", slug, "Reset stream", 2, work)


# ---------- stream report (clients/stream_report.py, run in the background) ----------

def _report_path(slug):
    return os.path.join(STATE_DIR, slug, "report.json")


@app.post("/api/companies/{slug}/stream/report")
def stream_report_run(slug: str):
    """Run the client program clients/stream_report.py for this company: read every Kafka topic and the Kinesis
    stream from the start (read-only: no consumer group, no checkpoint) and count the SQS queues."""
    _check_slug(slug)
    import stream_report

    def work(progress):
        progress(0, 0, "Reading Kafka, SQS and Kinesis")
        c = streaming.cluster()
        internal = streaming.bootstrap(c)[0] if c and c["State"] == "ACTIVE" else None
        t0 = time.time()
        r = stream_report.report([slug], show=3, bootstrap=internal)
        r.update({"company": slug, "ran": _now(), "seconds": round(time.time() - t0, 1)})
        path = _report_path(slug)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            json.dump(r, f, default=str)
        os.replace(path + ".tmp", path)
        k, ks = r.get("kafka") or {}, r.get("kinesis")
        return {"report": True,
                "kafka_messages": sum(x["messages"] for x in (k.get("companies") or {}).values()),
                "sqs_waiting": sum(q["waiting"] for qs in (r.get("sqs") or {}).values() if isinstance(qs, list) for q in qs),
                "kinesis_records": sum(s["records"] for s in ks) if isinstance(ks, list) else 0}

    return jobs.start(f"{slug}:report", slug, "Stream report", 0, work)


@app.get("/api/companies/{slug}/stream/report")
def stream_report_last(slug: str):
    """The last stream report, or {} if it has never run."""
    _check_slug(slug)
    try:
        with open(_report_path(slug), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


@app.get("/api/companies/{slug}/streaming/counts")
def streaming_counts(slug: str):
    """Message counts only (cheap), for updating the page while a stream runs."""
    _check_slug(slug)
    out = {"topics": {}, "queues": {}}
    c = streaming.cluster()
    if c and c["State"] == "ACTIVE":
        try:
            out["topics"] = streaming.topic_offsets(streaming.bootstrap(c)[0], [s["name"] for s in _kafka_specs(slug)])
        except Exception:  # noqa: BLE001 - counts are best effort
            pass
    for q in streaming.queue_status(slug):
        if q["exists"]:
            out["queues"][q["name"]] = {"messages": q["messages"], "in_flight": q["in_flight"]}
    out["kinesis"] = _stream_state(slug).get("kinesis_records", 0)
    return out


class ConsumeRequest(BaseModel):
    max: int = 100


# ---------- Kinesis Data Streams ----------

def kinesis_status(slug):
    name = streaming.kinesis_name(slug)
    out = {"name": name, "exists": False, "status": None, "created": False, "shards": [], "retention_hours": None,
           "mode": None, "arn": None, "partition_key": "<table>:<id>", "records": _stream_state(slug).get("kinesis_records", 0),
           "lease_table": streaming.kcl_table(slug), "error": None}
    try:
        s = streaming.kinesis_summary(name)
        if s:
            out.update({"exists": True, "status": s["StreamStatus"], "retention_hours": s.get("RetentionPeriodHours"),
                        "mode": (s.get("StreamModeDetails") or {}).get("StreamMode"), "arn": s.get("StreamARN"),
                        "created": s["StreamStatus"] == "ACTIVE"})
            if out["created"]:
                out["shards"] = streaming.kinesis_shards(name)
    except Exception as e:  # noqa: BLE001
        out["error"] = f"Can't reach Kinesis: {e}"
    return out


def _kinesis_ready(slug):
    name = streaming.kinesis_name(slug)
    s = streaming.kinesis_summary(name)
    if not s or s["StreamStatus"] != "ACTIVE":
        raise HTTPException(409, "Create the Kinesis data stream first.")
    return name


@app.post("/api/companies/{slug}/kinesis")
def kinesis_create(slug: str):
    """Create the company's Kinesis data stream: <company>-changes, 2 shards, 7-day retention."""
    _check_slug(slug)
    schema(slug)
    name = streaming.kinesis_name(slug)
    if streaming.kinesis_summary(name):
        raise HTTPException(409, "The Kinesis data stream already exists.")
    try:
        streaming.create_kinesis(name)
    except streaming.NotReady as e:
        raise HTTPException(504, str(e))
    return kinesis_status(slug)


@app.get("/api/companies/{slug}/kinesis/peek")
def kinesis_peek(slug: str):
    _check_slug(slug)
    name = _kinesis_ready(slug)
    return {"stream": name, "messages": streaming.peek_kinesis(name)}


@app.post("/api/companies/{slug}/kinesis/consume")
def kinesis_consume(slug: str, req: ConsumeRequest):
    """Sample consumer, KCL-style: read the next records after each shard's checkpoint in the DynamoDB lease table."""
    _check_slug(slug)
    if not 1 <= req.max <= 1000:
        raise HTTPException(400, "max must be between 1 and 1,000")
    return streaming.consume_kinesis(_kinesis_ready(slug), streaming.kcl_table(slug), req.max)


@app.delete("/api/companies/{slug}/kinesis/consume")
def kinesis_consume_reset(slug: str):
    _check_slug(slug)
    streaming.reset_kinesis_consumer(streaming.kcl_table(slug))
    return {"reset": True}


def _check_kinesis_archive(slug):
    if not _bucket_exists(_names(slug)["bucket"]):
        raise HTTPException(409, "Create the S3 landing-zone bucket first (S3 card).")
    _kinesis_ready(slug)


def _kinesis_archive(slug, progress=None):
    """One Kinesis -> S3 pass (Firehose-style). The checkpoints are saved only after the files are in S3."""
    lock = _archive_locks[slug + ":kinesis"]
    if not lock.acquire(blocking=False):
        return None
    try:
        bucket = _names(slug)["bucket"]
        name = _kinesis_ready(slug)
        landing = streaming.queue_url(f"{slug}-landing-events")
        if landing:
            streaming.connect_landing(bucket, landing, only_if_missing=True)
        st = _archive_state(slug)
        fmts = _archive_formats(st)
        started = time.time()
        r = streaming.archive_kinesis_to_s3(name, bucket, {t.snake: t for t in model(slug).tables}, fmts,
                                            st.get("kinesis", {}).get("checkpoints", {}), progress)
        with _archive_locks[slug]:
            st = _archive_state(slug)
            kn = st.setdefault("kinesis", {})
            kn["checkpoints"] = r["checkpoints"]
            kn["records"] = kn.get("records", 0) + r["records"]
            run = {"at": _now(), "seconds": round(time.time() - started, 1), "formats": fmts,
                   **{k: r[k] for k in ("records", "files", "bytes", "skipped")}}
            if r["records"] or r["skipped"]:
                kn["runs"] = (kn.get("runs", []) + [run])[-20:]
            _archive_save(slug, st)
        return {**run, "keys": r["keys"], "kinesis_archive": True}
    finally:
        lock.release()


@app.post("/api/companies/{slug}/stream/kinesis-archive")
def stream_kinesis_archive(slug: str):
    """Archive the Kinesis stream to S3 from each shard's archive checkpoint, like Amazon Data Firehose."""
    _check_slug(slug)
    _check_kinesis_archive(slug)

    def work(progress):
        r = _kinesis_archive(slug, lambda n: progress(n, None, "Reading shards and writing files"))
        if r is None:
            raise HTTPException(409, "A Kinesis archive run is already going (the stream archives every minute).")
        return r

    return jobs.start(f"{slug}:kinesisarchive", slug, "Archive Kinesis to S3", 1, work)


@app.delete("/api/companies/{slug}/stream/kinesis-archive")
def stream_kinesis_archive_delete(slug: str):
    """Delete the Kinesis archive files and its checkpoints, so the next run archives everything still in the stream."""
    _check_slug(slug)
    bucket = _names(slug)["bucket"]

    def work(progress):
        with _archive_locks[slug + ":kinesis"]:
            n = streaming.delete_archive(bucket, streaming.KINESIS_ARCHIVE_PREFIX) if _bucket_exists(bucket) else 0
            with _archive_locks[slug]:
                st = _archive_state(slug)
                st["kinesis"] = {}
                _archive_save(slug, st)
        return {"deleted_files": n, "deltas_reset": False}

    return jobs.start(f"{slug}:kinesisarchive", slug, "Delete Kinesis archive", 1, work)


@app.post("/api/companies/{slug}/kafka/consume")
def kafka_consume(slug: str, req: ConsumeRequest):
    """Sample consumer: read the next messages from the company's topics as group <company>-sample-consumer."""
    _check_slug(slug)
    if not 1 <= req.max <= 1000:
        raise HTTPException(400, "max must be between 1 and 1,000")
    internal = _kafka_internal()
    topics = [s["name"] for s in _kafka_specs(slug)]
    if not set(topics) <= streaming.existing_topics(internal):
        raise HTTPException(409, "Create the Kafka topics first.")
    return streaming.consume_sample(internal, topics, streaming.sample_group(slug), req.max)


@app.delete("/api/companies/{slug}/kafka/consume")
def kafka_consume_reset(slug: str):
    _check_slug(slug)
    streaming.reset_group(_kafka_internal(), streaming.sample_group(slug))
    return {"reset": True}


class SqsConsumeRequest(BaseModel):
    queue: str
    max: int = 10
    action: str = "process"   # process: receive and delete | fail: receive without deleting until it's moved
                              # to the dead-letter queue | redrive: move a dead-letter queue's messages back


@app.post("/api/companies/{slug}/sqs/consume")
def sqs_consume(slug: str, req: SqsConsumeRequest):
    """Sample SQS consumer for one of the company's queues."""
    _check_slug(slug)
    specs = {q["name"]: q for q in streaming.queue_specs(slug)}
    spec = specs.get(req.queue)
    if not spec:
        raise HTTPException(404, "Unknown queue")
    url = streaming.queue_url(req.queue)
    if not url:
        raise HTTPException(409, "Create the SQS queues first.")
    if req.action == "process":
        if not 1 <= req.max <= 1000:
            raise HTTPException(400, "max must be between 1 and 1,000")
        return {"queue": req.queue, "action": "process", **streaming.consume_queue(url, req.max)}
    if req.action == "fail":
        if not spec.get("dlq"):
            raise HTTPException(400, "A dead-letter queue has no dead-letter queue of its own.")
        dlq = streaming.queue_url(spec["dlq"])
        return {"queue": req.queue, "action": "fail", "dlq": spec["dlq"], **streaming.fail_one(url, dlq)}
    if req.action == "redrive":
        if spec["kind"] != "dead-letter":
            raise HTTPException(400, "Only a dead-letter queue can be moved back.")
        source = next(n for n, q in specs.items() if q.get("dlq") == req.queue)
        return {"queue": req.queue, "action": "redrive", "source": source, **streaming.redrive(url)}
    raise HTTPException(400, "action must be process, fail or redrive")


@app.get("/api/companies/{slug}/kafka/peek")
def kafka_peek(slug: str, table: str = Query(...)):
    _check_slug(slug)
    spec = next((s for s in _kafka_specs(slug) if s["table"] == table), None)
    if not spec:
        raise HTTPException(404, "Unknown table")
    return {"topic": spec["name"], "messages": streaming.peek_topic(_kafka_internal(), spec["name"])}


@app.get("/api/companies/{slug}/sqs/peek")
def sqs_peek(slug: str, queue: str = Query(...)):
    _check_slug(slug)
    if queue not in {q["name"] for q in streaming.queue_specs(slug)}:
        raise HTTPException(404, "Unknown queue")
    url = streaming.queue_url(queue)
    if not url:
        raise HTTPException(404, "The queue doesn't exist yet.")
    return {"queue": queue, "messages": streaming.peek_queue(url)}


# ---------- status and jobs ----------

@app.get("/api/companies/{slug}/status")
def status(slug: str):
    _check_slug(slug)
    schema(slug)
    return {"company": slug, "rds": rds_status(slug), "s3": s3_status(slug), "dynamodb": dynamodb_status(slug),
            "docdb": docdb_status(slug), "streaming": streaming_status(slug),
            "sizes": list(datasets.TARGETS), "targets": TARGETS,
            "files": datasets.FILES, "delta": {"min": DELTA_MIN, "max": DELTA_MAX},
            "formats": list(formats.FORMATS), "jobs": jobs.running_for(slug)}


@app.get("/api/jobs/{job_id}")
def job(job_id: str):
    return jobs.get(job_id)


@app.get("/api/health")
def health():
    return {"ok": True}


def _attachment(name):
    return {"Content-Disposition": f'attachment; filename="{name}"'}
