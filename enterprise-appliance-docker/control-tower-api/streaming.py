"""Real-time change streams: Amazon MSK (Kafka, run by Floci as a Redpanda broker) and Amazon SQS.

Every change is one message in a Debezium-style envelope, the format most CDC pipelines use:
  {"op": "r|c|u|d", "before": {...} | null, "after": {...} | null, "ts_ms": 1764390000000,
   "source": {"company", "db", "schema", "table", "snapshot", "batch_id", "seq"}}
  r = snapshot read, c = insert, u = update, d = delete. Columns are snake_case, like the Postgres tables.
  Updates carry only "after" (like Postgres' default replica identity); deletes carry the deleted row in "before".

Kafka: one topic per table, <company>.<schema>.<table>, 3 partitions, keyed by primary key, so every change to a
row lands on the same partition in order. Master tables use compacted topics (the latest value per key is kept;
a delete is followed by a tombstone, a null value, that removes the key). Transaction tables use normal topics
kept for 7 days. The producer is idempotent with acks=all.

SQS: a Standard queue and a FIFO queue get the same messages, each with a dead-letter queue (after 3 failed
receives). FIFO messages are grouped per row (<table>:<pk>), so changes to one row are delivered in order.
A third queue receives S3 event notifications when files land in the company's landing-zone bucket.
"""
import json
import os
import threading
import time
import uuid
import zlib
from concurrent.futures import ThreadPoolExecutor

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from confluent_kafka import Consumer, KafkaException, Producer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

from decimal import Decimal

import formats

MSK_CLUSTER = os.environ.get("MSK_CLUSTER_NAME", "tinitiate-msk")
KAFKA_UI_URL = os.environ.get("KAFKA_UI_URL", "http://localhost:8090").rstrip("/")
MSK_WAIT_SECONDS = int(os.environ.get("MSK_WAIT_SECONDS", "180"))
PARTITIONS = 3
TX_RETENTION_MS = 7 * 24 * 3600 * 1000
MAX_RECEIVES = 3
FORMAT_PREFIXES = list(formats.FORMATS)   # landing-zone folders written by the S3 loads
ARCHIVE_PREFIX = "stream"                 # landing-zone folder for the Kafka -> S3 archive
SQS_ARCHIVE_PREFIX = "sqs"                # landing-zone folder for the SQS -> S3 archive
KINESIS_ARCHIVE_PREFIX = "kinesis"        # landing-zone folder for the Kinesis -> S3 archive (Firehose-style)
LANDING_PREFIXES = FORMAT_PREFIXES + [ARCHIVE_PREFIX, SQS_ARCHIVE_PREFIX, KINESIS_ARCHIVE_PREFIX]   # S3 events
KINESIS_SHARDS = 2
KINESIS_RETENTION_HOURS = 168             # 7 days, like the Kafka transaction topics
ARCHIVE_ROWS_PER_FILE = 10_000
ARCHIVE_FORMATS = {   # format: (extension, content type)
    "json": ("jsonl", "application/x-ndjson"),
    "csv": ("csv", "text/csv"),
    "parquet": ("parquet", "application/vnd.apache.parquet"),
}
CHANGE_TYPES = {"r": "SNAPSHOT", "c": "INSERT", "u": "UPDATE", "d": "DELETE"}

_cfg = Config(retries={"max_attempts": 3})
msk = boto3.client("kafka", config=_cfg)
sqs = boto3.client("sqs", config=Config(retries={"max_attempts": 5}, max_pool_connections=16))
s3 = boto3.client("s3", config=Config(retries={"max_attempts": 3}, s3={"addressing_style": "path"}))
kinesis = boto3.client("kinesis", config=Config(retries={"max_attempts": 5}))
ddb = boto3.client("dynamodb", config=_cfg)


class NotReady(Exception):
    pass


# ---------- MSK cluster ----------

def cluster():
    for c in msk.list_clusters(ClusterNameFilter=MSK_CLUSTER).get("ClusterInfoList", []):
        if c["ClusterName"] == MSK_CLUSTER:
            return c
    return None


def create_cluster():
    msk.create_cluster(ClusterName=MSK_CLUSTER, KafkaVersion="3.6.0", NumberOfBrokerNodes=1,
                       BrokerNodeGroupInfo={"InstanceType": "kafka.m5.large", "ClientSubnets": ["subnet-a", "subnet-b"]})


def wait_cluster():
    deadline = time.time() + MSK_WAIT_SECONDS
    while True:
        c = cluster()
        if c and c["State"] == "ACTIVE":
            return c
        if time.time() > deadline:
            raise NotReady("The Kafka cluster is still starting. Try again in a minute.")
        time.sleep(2)


def bootstrap(c):
    """(address for containers, address for your machine or None)."""
    brokers = msk.get_bootstrap_brokers(ClusterArn=c["ClusterArn"]).get("BootstrapBrokerString", "")
    parts = [b for b in brokers.split(",") if b]
    internal = next((b for b in parts if not b.startswith("localhost")), parts[0] if parts else None)
    host = next((b for b in parts if b.startswith("localhost")), None)
    return internal, host


def admin(internal):
    return AdminClient({"bootstrap.servers": internal, "socket.timeout.ms": 5000})


# ---------- topics ----------

def topic_name(slug, table):
    return f"{slug}.{table.schema}.{table.snake}"


def topic_specs(slug, tables, masters):
    specs = []
    for t in tables:
        compact = t.name in masters
        cfg = {"cleanup.policy": "compact"} if compact else {"cleanup.policy": "delete",
                                                              "retention.ms": str(TX_RETENTION_MS)}
        specs.append({"name": topic_name(slug, t), "table": t.snake, "kind": "compacted" if compact else "7-day",
                      "config": cfg})
    return specs


def existing_topics(internal):
    return set(admin(internal).list_topics(timeout=5).topics)


def create_topics(internal, specs):
    have = existing_topics(internal)
    new = [NewTopic(s["name"], num_partitions=PARTITIONS, replication_factor=1, config=s["config"])
           for s in specs if s["name"] not in have]
    if new:
        a = admin(internal)   # keep the client alive until the futures finish
        for f in a.create_topics(new, operation_timeout=15).values():
            f.result()


def delete_topics(internal, names):
    have = existing_topics(internal)
    gone = [n for n in names if n in have]
    if gone:
        a = admin(internal)
        for f in a.delete_topics(gone, operation_timeout=15).values():
            f.result()
    for _ in range(30):   # deletes finish in the background
        if not set(gone) & existing_topics(internal):
            return
        time.sleep(0.5)


def _consumer(internal):
    return Consumer({"bootstrap.servers": internal, "group.id": f"control-tower-peek-{uuid.uuid4().hex[:8]}",
                     "enable.auto.commit": False, "socket.timeout.ms": 5000, "session.timeout.ms": 6000})


def topic_offsets(internal, names):
    """{topic: messages written (sum of partition end offsets)}."""
    c = _consumer(internal)
    try:
        meta = c.list_topics(timeout=5).topics
        out = {}
        for n in names:
            if n not in meta:
                continue
            out[n] = sum(c.get_watermark_offsets(TopicPartition(n, p), timeout=5)[1] for p in meta[n].partitions)
        return out
    finally:
        c.close()


def peek_topic(internal, name, n=5):
    """The newest n messages of a topic (across its partitions), newest first."""
    c = _consumer(internal)
    try:
        meta = c.list_topics(name, timeout=5).topics.get(name)
        if not meta or meta.error:
            return []
        parts, ends = [], {}
        for p in meta.partitions:
            low, high = c.get_watermark_offsets(TopicPartition(name, p), timeout=5)
            if high > low:
                parts.append(TopicPartition(name, p, max(low, high - n)))
                ends[p] = high
        if not parts:
            return []
        c.assign(parts)
        got, deadline = [], time.time() + 5
        while ends and time.time() < deadline:
            m = c.poll(0.5)
            if m is None or m.error():
                continue
            got.append(m)
            if m.offset() + 1 >= ends.get(m.partition(), 0):
                ends.pop(m.partition(), None)
        got.sort(key=lambda m: (m.timestamp()[1], m.offset()), reverse=True)
        return [{"partition": m.partition(), "offset": m.offset(),
                 "key": m.key().decode() if m.key() else None,
                 "value": json.loads(m.value()) if m.value() else None,
                 "headers": {k: v.decode() for k, v in (m.headers() or [])}} for m in got[:n]]
    finally:
        c.close()


def sample_group(slug):
    return f"{slug}-sample-consumer"


def consume_sample(internal, topics, group, max_n=100, wait=10):
    """Read up to max_n messages for a consumer group and commit how far it got, like an application does.
    Each call carries on from the group's last commit. To answer quickly it assigns the partitions itself instead
    of subscribing (which waits for the group to rebalance); the committed positions and lag are the same.
    Returns what was read and the group's lag per partition."""
    c = Consumer({"bootstrap.servers": internal, "group.id": group, "enable.auto.commit": False,
                  "client.id": f"{group}-demo"})
    got, done_to = [], {}
    try:
        meta = c.list_topics(timeout=5).topics
        tps = [TopicPartition(t, p) for t in topics if t in meta for p in sorted(meta[t].partitions)]
        start, ends = {}, {}
        for tp in c.committed(tps, timeout=10):
            low, high = c.get_watermark_offsets(tp, timeout=5)
            key = (tp.topic, tp.partition)
            start[key] = tp.offset if tp.offset >= 0 else low   # never committed: from the beginning
            ends[key] = high
        todo = {k for k in start if start[k] < ends[k]}
        if todo:
            c.assign([TopicPartition(t, p, start[(t, p)]) for t, p in sorted(todo)])
            deadline, idle = time.time() + wait, None
            while todo and len(got) < max_n and time.time() < deadline:
                m = c.poll(0.3)
                if m is None:
                    idle = idle or time.time()
                    if got and time.time() - idle > 1.5:   # caught up (compaction can leave offset gaps)
                        break
                    continue
                idle = None
                if m.error():
                    continue
                got.append(m)
                key = (m.topic(), m.partition())
                done_to[key] = m.offset() + 1
                if done_to[key] >= ends[key]:
                    todo.discard(key)
            if done_to:
                c.commit(offsets=[TopicPartition(t, p, o) for (t, p), o in done_to.items()], asynchronous=False)
        parts = []
        for key in sorted(start):
            pos = done_to.get(key, start[key])
            parts.append({"topic": key[0], "partition": key[1], "committed": pos, "end": ends[key],
                          "lag": max(0, ends[key] - pos)})
    finally:
        c.close()
    by_table = {}
    for m in got:
        v = json.loads(m.value()) if m.value() else None
        table = m.topic().rsplit(".", 1)[-1]
        op = v["op"] if v else "tombstone"
        by_table.setdefault(table, {}).setdefault(op, 0)
        by_table[table][op] += 1
    last = [{"topic": m.topic(), "partition": m.partition(), "offset": m.offset(),
             "key": m.key().decode() if m.key() else None,
             "value": json.loads(m.value()) if m.value() else None} for m in got[-3:]]
    return {"group": group, "read": len(got), "by_table": by_table, "last": last[::-1],
            "lag": sum(x["lag"] for x in parts), "partitions": parts}


def archive_group(slug):
    return f"{slug}-s3-archive"


def _positions(c, topics):
    """{(topic, partition): (start, end)}: where the consumer's group carries on from, and the end of each partition."""
    meta = c.list_topics(timeout=5).topics
    tps = [TopicPartition(t, p) for t in topics if t in meta for p in sorted(meta[t].partitions)]
    out = {}
    for tp in c.committed(tps, timeout=10) if tps else []:
        low, high = c.get_watermark_offsets(tp, timeout=5)
        out[(tp.topic, tp.partition)] = (tp.offset if tp.offset >= 0 else low, high)
    return out


def group_lag(internal, topics, group):
    """Messages the group hasn't committed yet, over all partitions of the topics."""
    c = Consumer({"bootstrap.servers": internal, "group.id": group, "enable.auto.commit": False})
    try:
        return sum(max(0, end - start) for start, end in _positions(c, topics).values())
    finally:
        c.close()


def _event_row(table, v):
    """A change event flattened to a table row (original column names), for CSV and Parquet: the row's values
    (after, or before for a delete) plus change_type, change_ts, batch_id and seq."""
    values = v["before"] if v["op"] == "d" else v["after"]
    row = {}
    for c in table.columns:
        x = (values or {}).get(c.snake)
        if x is not None and c.type in ("decimal", "numeric", "money"):
            x = Decimal(str(x))
        elif x is not None and c.type == "bit":
            x = bool(x)
        row[c.name] = x
    ts = v.get("ts_ms") or 0
    row["change_type"] = CHANGE_TYPES[v["op"]]
    row["change_ts"] = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(ts / 1000)) + f".{ts % 1000:03d}Z"
    row["batch_id"] = v["source"].get("batch_id")
    row["seq"] = v["source"].get("seq")
    return row


def archive_to_s3(internal, topics, group, bucket, tables, fmts=("json",), progress=None, wait=30):
    """Kafka -> S3, like the Kafka Connect S3 sink: read every message the archive group hasn't archived yet, write
    them as files per table, date and hour (of the event) in each picked format, then commit. Tombstones (null
    values) are skipped. A file is named after its topic partition and first offset, so a rerun after a failure
    rewrites the same files instead of duplicating them.
    Key: stream/<format>/<table>/date=YYYY-MM-DD/hour=HH/<table>+<partition>+<first offset>.<ext>
    json: the change events exactly as in Kafka. csv, parquet: one row per event (see _event_row).
    tables: {snake name: tsql Table}."""
    c = Consumer({"bootstrap.servers": internal, "group.id": group, "enable.auto.commit": False,
                  "client.id": f"{group}-sink"})
    files, records, skipped, done_to = [], 0, 0, {}
    buffers = {}   # (table, partition, date, hour) -> [first offset, [raw values]]

    def flush(key):
        first, raw = buffers.pop(key)
        table, part, day, hour = key
        for fmt in fmts:
            ext, content_type = ARCHIVE_FORMATS[fmt]
            name = f"{ARCHIVE_PREFIX}/{fmt}/{table}/date={day}/hour={hour}/{table}+{part}+{first:010d}.{ext}"
            if fmt == "json":
                body = ("\n".join(x.decode() for x in raw) + "\n").encode()
            else:
                t = tables[table]
                body = formats.WRITERS[fmt](t, [_event_row(t, json.loads(x)) for x in raw], delta=True)
            s3.put_object(Bucket=bucket, Key=name, Body=body, ContentType=content_type)
            files.append({"key": name, "format": fmt, "records": len(raw), "bytes": len(body)})

    try:
        pos = _positions(c, topics)
        todo = {k for k, (start, end) in pos.items() if start < end}
        total = sum(end - start for start, end in pos.values() if end > start)
        if todo:
            c.assign([TopicPartition(t, p, pos[(t, p)][0]) for t, p in sorted(todo)])
            deadline, idle = time.time() + wait, None
            while todo and time.time() < deadline:
                m = c.poll(0.3)
                if m is None:
                    idle = idle or time.time()
                    if time.time() - idle > 2:   # nothing more arriving (compaction can leave offset gaps)
                        break
                    continue
                idle = None
                if m.error():
                    continue
                key = (m.topic(), m.partition())
                done_to[key] = m.offset() + 1
                if done_to[key] >= pos[key][1]:
                    todo.discard(key)
                if m.value() is None:
                    skipped += 1
                    continue
                v = json.loads(m.value())
                t = time.gmtime(v.get("ts_ms", m.timestamp()[1]) / 1000)
                bkey = (m.topic().rsplit(".", 1)[-1], m.partition(), time.strftime("%Y-%m-%d", t), time.strftime("%H", t))
                buf = buffers.setdefault(bkey, [m.offset(), []])
                buf[1].append(m.value())
                records += 1
                if len(buf[1]) >= ARCHIVE_ROWS_PER_FILE:
                    flush(bkey)
                if progress and (records + skipped) % 500 == 0:
                    progress(records + skipped, total)
            for bkey in list(buffers):
                flush(bkey)
            if done_to:   # commit only after the files are in S3: at-least-once, like Kafka Connect
                c.commit(offsets=[TopicPartition(t, p, o) for (t, p), o in done_to.items()], asynchronous=False)
        lag = sum(max(0, end - done_to.get(k, start)) for k, (start, end) in pos.items())
    finally:
        c.close()
    return {"records": records, "tombstones_skipped": skipped, "files": len(files),
            "bytes": sum(f["bytes"] for f in files), "keys": [f["key"] for f in files[-5:]], "lag": lag}


def archive_listing(bucket, prefix=ARCHIVE_PREFIX):
    """{format: {"files", "bytes"}} under an archive folder laid out as <prefix>/<format>/..."""
    out = {}
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=f"{prefix}/"):
        for o in page.get("Contents", []):
            fmt = o["Key"].split("/")[1]
            f = out.setdefault(fmt if fmt in ARCHIVE_FORMATS else "other", {"files": 0, "bytes": 0})
            f["files"] += 1
            f["bytes"] += o["Size"]
    return out


def _write_events(bucket, name_base, table, events, fmts, files):
    """Write change events (already in order) as one file per format: <name_base with {fmt}>.<ext>."""
    for fmt in fmts:
        ext, content_type = ARCHIVE_FORMATS[fmt]
        name = name_base.format(fmt=fmt) + "." + ext
        if fmt == "json":
            body = ("\n".join(json.dumps(v, separators=(",", ":"), ensure_ascii=False) for v in events) + "\n").encode()
        else:
            body = formats.WRITERS[fmt](table, [_event_row(table, v) for v in events], delta=True)
        s3.put_object(Bucket=bucket, Key=name, Body=body, ContentType=content_type)
        files.append({"key": name, "format": fmt, "records": len(events), "bytes": len(body)})


def archive_queue_to_s3(url, queue, bucket, tables, fmts=("json",), progress=None, chunk=1000, wait=120):
    """SQS -> S3, like an SQS-triggered Lambda that writes batches to S3: receive up to `chunk` messages, write the
    change events as files per table, date and hour (sorted by seq), then delete those messages. Repeats until the
    queue is empty (or `wait` seconds pass). Unlike the Kafka archive this consumes the queue: archived messages are
    gone from SQS. Messages that aren't change events are left in the queue (after 3 tries SQS moves them to the
    dead-letter queue).
    Key: sqs/<queue>/<format>/<table>/date=YYYY-MM-DD/hour=HH/<table>+<run time>+<part>.<ext>"""
    run = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    files, records, other, part = [], 0, 0, 0
    deadline = time.time() + wait
    while time.time() < deadline:
        msgs, empty = [], 0
        while len(msgs) < chunk and empty < 2:
            got = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=10, WaitTimeSeconds=1,
                                      VisibilityTimeout=300).get("Messages", [])   # hidden while we write
            if not got:
                empty += 1
                continue
            empty = 0
            msgs += got
        if not msgs:
            break
        groups, done = {}, []
        for m in msgs:
            try:
                v = json.loads(m["Body"])
            except ValueError:
                v = None
            if not (isinstance(v, dict) and "op" in v and "source" in v and v["source"].get("table") in tables):
                other += 1   # not a change event: leave it (visible again in 5 minutes)
                continue
            t = time.gmtime(v.get("ts_ms", 0) / 1000)
            groups.setdefault((v["source"]["table"], time.strftime("%Y-%m-%d", t), time.strftime("%H", t)), []).append(v)
            done.append(m)
        for (table, day, hour), events in sorted(groups.items()):
            part += 1
            events.sort(key=lambda v: v["source"].get("seq") or 0)   # a Standard queue doesn't keep the order
            _write_events(bucket, f"{SQS_ARCHIVE_PREFIX}/{queue}/{{fmt}}/{table}/date={day}/hour={hour}/"
                                  f"{table}+{run}+{part:04d}", tables[table], events, fmts, files)
        # Delete only after the files are in S3: a crash in between means the messages come back and are archived
        # again (at-least-once), never lost.
        for i in range(0, len(done), 10):
            sqs.delete_message_batch(QueueUrl=url, Entries=[{"Id": str(j), "ReceiptHandle": m["ReceiptHandle"]}
                                                            for j, m in enumerate(done[i:i + 10])])
        records += len(done)
        if progress:
            progress(records)
        # Carry on even after a short chunk: a FIFO queue holds back a row's next message until the previous one is
        # deleted, so a chunk can come up short while the queue isn't empty. Stop when a pass receives nothing.
    waiting, in_flight = _counts(url)
    return {"records": records, "left_in_queue": other, "files": len(files),
            "bytes": sum(f["bytes"] for f in files), "keys": [f["key"] for f in files[-5:]],
            "waiting": waiting, "in_flight": in_flight}


def sqs_archive_listing(bucket):
    """{queue: {format: {"files", "bytes"}}} under the SQS archive folder."""
    out = {}
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=f"{SQS_ARCHIVE_PREFIX}/"):
        for o in page.get("Contents", []):
            parts = o["Key"].split("/")
            if len(parts) < 3:
                continue
            f = out.setdefault(parts[1], {}).setdefault(parts[2], {"files": 0, "bytes": 0})
            f["files"] += 1
            f["bytes"] += o["Size"]
    return out


def delete_archive(bucket, prefix=ARCHIVE_PREFIX):
    keys = [o["Key"] for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=f"{prefix}/")
            for o in page.get("Contents", [])]
    for i in range(0, len(keys), 1000):
        s3.delete_objects(Bucket=bucket, Delete={"Objects": [{"Key": k} for k in keys[i:i + 1000]], "Quiet": True})
    return len(keys)


def reset_group(internal, group):
    """Forget the group's committed positions, so it reads from the beginning again."""
    a = admin(internal)
    try:
        for f in a.delete_consumer_groups([group], request_timeout=10).values():
            f.result()
    except KafkaException as e:
        if "GROUP_ID_NOT_FOUND" not in str(e):
            raise


# ---------- SQS ----------

def queue_specs(slug):
    """Queues per company, in display order. Each change queue has a dead-letter queue."""
    return [
        {"name": f"{slug}-changes", "kind": "standard", "dlq": f"{slug}-changes-dlq"},
        {"name": f"{slug}-changes.fifo", "kind": "fifo", "dlq": f"{slug}-changes-dlq.fifo"},
        {"name": f"{slug}-landing-events", "kind": "s3-events", "dlq": f"{slug}-landing-events-dlq"},
        {"name": f"{slug}-changes-dlq", "kind": "dead-letter"},
        {"name": f"{slug}-changes-dlq.fifo", "kind": "dead-letter"},
        {"name": f"{slug}-landing-events-dlq", "kind": "dead-letter"},
    ]


def queue_url(name):
    try:
        return sqs.get_queue_url(QueueName=name)["QueueUrl"]
    except ClientError as e:
        if "NonExistentQueue" in e.response["Error"]["Code"] or e.response["Error"]["Code"] == "QueueDoesNotExist":
            return None
        raise


def _arn(url):
    return sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]


def create_queues(slug):
    specs = queue_specs(slug)
    arns = {}
    for s in specs[::-1]:   # dead-letter queues first
        attrs = {"MessageRetentionPeriod": str(4 * 24 * 3600), "VisibilityTimeout": "30"}
        if s["name"].endswith(".fifo"):
            attrs["FifoQueue"] = "true"
        if s.get("dlq"):
            attrs["RedrivePolicy"] = json.dumps({"deadLetterTargetArn": arns[s["dlq"]],
                                                 "maxReceiveCount": str(MAX_RECEIVES)})
        if s["kind"] == "dead-letter":
            attrs["MessageRetentionPeriod"] = str(14 * 24 * 3600)
        url = sqs.create_queue(QueueName=s["name"], Attributes=attrs)["QueueUrl"]
        arns[s["name"]] = _arn(url)
    return arns


def queue_status(slug):
    out = []
    for s in queue_specs(slug):
        url = queue_url(s["name"])
        q = {"name": s["name"], "kind": s["kind"], "exists": bool(url), "url": url, "messages": 0, "in_flight": 0}
        if url:
            a = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=[
                "ApproximateNumberOfMessages", "ApproximateNumberOfMessagesNotVisible"])["Attributes"]
            q["messages"] = int(a.get("ApproximateNumberOfMessages", 0))
            q["in_flight"] = int(a.get("ApproximateNumberOfMessagesNotVisible", 0))
        out.append(q)
    return out


def purge_queues(slug):
    for s in queue_specs(slug):
        url = queue_url(s["name"])
        if url:
            sqs.purge_queue(QueueUrl=url)


def peek_queue(url, n=5):
    """Messages waiting in a queue, without receiving them (Floci's inspection endpoint), newest first."""
    base = os.environ.get("AWS_ENDPOINT_URL", "http://floci:4566").rstrip("/")
    import urllib.parse
    import urllib.request
    with urllib.request.urlopen(f"{base}/_aws/sqs/messages?QueueUrl={urllib.parse.quote(url, safe='')}",
                                timeout=10) as r:
        msgs = json.loads(r.read()).get("messages", [])
    msgs.sort(key=lambda m: int(m.get("Attributes", {}).get("SentTimestamp", 0)), reverse=True)
    out = []
    for m in msgs[:n]:
        try:
            body = json.loads(m["Body"])
        except ValueError:
            body = m["Body"]
        out.append({"id": m.get("MessageId"), "body": body,
                    "attributes": {k: v.get("StringValue") for k, v in (m.get("MessageAttributes") or {}).items()},
                    "group": m.get("Attributes", {}).get("MessageGroupId")})
    return out


def _summary(body):
    """(kind, detail) of a message body: a change event, an S3 file event or something else."""
    try:
        v = json.loads(body)
    except ValueError:
        return "other", None
    if isinstance(v, dict) and "op" in v and "source" in v:
        return "change", (v["source"].get("table"), v["op"])
    if isinstance(v, dict) and "Records" in v:
        r = v["Records"][0]
        return "file", {"event": r.get("eventName"), "key": r["s3"]["object"]["key"], "size": r["s3"]["object"].get("size")}
    if isinstance(v, dict) and v.get("Event") == "s3:TestEvent":
        return "file", {"event": "s3:TestEvent", "key": None, "size": None}
    return "other", None


def _counts(url):
    a = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["ApproximateNumberOfMessages",
                                                               "ApproximateNumberOfMessagesNotVisible"])["Attributes"]
    return int(a.get("ApproximateNumberOfMessages", 0)), int(a.get("ApproximateNumberOfMessagesNotVisible", 0))


def consume_queue(url, max_n=10):
    """Receive, process and delete up to max_n messages, 10 per call, like a worker. Returns what it read."""
    read, by_table, files, last = 0, {}, [], None
    empty = 0
    while read < max_n and empty < 2:
        msgs = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=min(10, max_n - read), WaitTimeSeconds=1,
                                   VisibilityTimeout=30, AttributeNames=["All"],
                                   MessageAttributeNames=["All"]).get("Messages", [])
        if not msgs:
            empty += 1
            continue
        empty = 0
        for m in msgs:
            kind, detail = _summary(m["Body"])
            if kind == "change":
                by_table.setdefault(detail[0], {}).setdefault(detail[1], 0)
                by_table[detail[0]][detail[1]] += 1
            elif kind == "file":
                files.append(detail)
            last = m
        # "Processing" is just reading here; deleting tells SQS the message is done, so nobody gets it again.
        sqs.delete_message_batch(QueueUrl=url, Entries=[{"Id": str(i), "ReceiptHandle": m["ReceiptHandle"]}
                                                        for i, m in enumerate(msgs)])
        read += len(msgs)
    waiting, in_flight = _counts(url)
    return {"read": read, "by_table": by_table, "files": files[-10:], "file_count": len(files),
            "last": _public(last), "waiting": waiting, "in_flight": in_flight}


def fail_one(url, dlq_url, max_receives=MAX_RECEIVES):
    """Receive the first waiting message again and again without deleting it, as a consumer that keeps failing
    would. After max_receives failed tries SQS moves it to the dead-letter queue."""
    first, tries = None, 0
    before = _counts(dlq_url)[0]
    for _ in range(max_receives + 2):
        msgs = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=1, VisibilityTimeout=0,
                                   AttributeNames=["All"], MessageAttributeNames=["All"]).get("Messages", [])
        if msgs and first is None:
            first = msgs[0]
        if not msgs or msgs[0]["MessageId"] != first["MessageId"]:
            break   # it's no longer the next message: SQS moved it
        tries += 1
    if first is None:
        return {"failed": None, "tries": 0, "moved": False}
    moved = _counts(dlq_url)[0] > before
    return {"failed": _public(first), "tries": tries, "moved": moved, "dlq_waiting": _counts(dlq_url)[0],
            "waiting": _counts(url)[0]}


def redrive(dlq_url, wait=15):
    """Move every message in a dead-letter queue back to the queue it came from (StartMessageMoveTask)."""
    arn = _arn(dlq_url)
    sqs.start_message_move_task(SourceArn=arn)
    deadline = time.time() + wait
    status = None
    while time.time() < deadline:
        tasks = sqs.list_message_move_tasks(SourceArn=arn).get("Results", [])
        status = tasks[0].get("Status") if tasks else None
        if status in ("COMPLETED", "FAILED", "CANCELLED"):
            break
        time.sleep(0.5)
    return {"status": status, "dlq_waiting": _counts(dlq_url)[0]}


def _public(m):
    if not m:
        return None
    try:
        body = json.loads(m["Body"])
    except ValueError:
        body = m["Body"]
    return {"id": m.get("MessageId"), "receive_count": m.get("Attributes", {}).get("ApproximateReceiveCount"),
            "group": m.get("Attributes", {}).get("MessageGroupId"),
            "attributes": {k: v.get("StringValue") for k, v in (m.get("MessageAttributes") or {}).items()},
            "body": body}


# ---------- S3 landing zone -> SQS ----------

def _landing_rules(bucket, queue_arn):
    try:
        cfg = s3.get_bucket_notification_configuration(Bucket=bucket)
    except ClientError:
        return set()
    return {q.get("Id") for q in cfg.get("QueueConfigurations", []) if q.get("QueueArn") == queue_arn}


def landing_connected(bucket, queue_arn):
    return bool(_landing_rules(bucket, queue_arn))


def connect_landing(bucket, queue_url, only_if_missing=False):
    """Send an event to the queue for every file created under a format folder or the stream archive folder
    (not the _control_tower state). only_if_missing: do nothing if every rule is already there."""
    arn = _arn(queue_url)
    if only_if_missing and _landing_rules(bucket, arn) >= {f"landing-{p}" for p in LANDING_PREFIXES}:
        return
    s3.put_bucket_notification_configuration(Bucket=bucket, NotificationConfiguration={"QueueConfigurations": [
        {"Id": f"landing-{p}", "QueueArn": arn, "Events": ["s3:ObjectCreated:*"],
         "Filter": {"Key": {"FilterRules": [{"Name": "prefix", "Value": f"{p}/"}]}}} for p in LANDING_PREFIXES]})
    _drop_test_events(queue_url)


def _drop_test_events(url):
    """S3 sends an s3:TestEvent when notifications are set up (Floci: one per rule). Remove them, so the queue
    only holds real file events. Other messages are left alone and visible (checked first without receiving,
    so real messages don't use up a receive)."""
    if not any(m["body"] == "s3:TestEvent" or (isinstance(m["body"], dict) and m["body"].get("Event") == "s3:TestEvent")
               for m in peek_queue(url, 1000)):
        return
    for _ in range(5):
        msgs = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=10, VisibilityTimeout=0,
                                   WaitTimeSeconds=1).get("Messages", [])
        tests = [m for m in msgs if '"s3:TestEvent"' in m["Body"]]
        if tests:
            sqs.delete_message_batch(QueueUrl=url, Entries=[{"Id": str(i), "ReceiptHandle": m["ReceiptHandle"]}
                                                            for i, m in enumerate(tests)])
        if len(tests) < len(msgs) or not msgs:
            return


# ---------- messages ----------

OPS = {"INSERT": "c", "UPDATE": "u", "DELETE": "d", "SNAPSHOT": "r"}
DELTA_COLS = ("change_type", "change_ts", "batch_id")


def _values(table, row):
    return {c.snake: formats._json_value(row.get(c.name)) for c in table.columns}


class Envelope:
    """Builds the key and value of each change message."""

    def __init__(self, slug, database, tables):
        self.slug, self.database = slug, database
        self.tables = {t.name: t for t in tables}

    def build(self, name, row, kind, seq, batch_id):
        t = self.tables[name]
        values = _values(t, row)
        op = OPS[kind]
        pk = t.column(t.primary_key[0]).snake
        key = {pk: values[pk]}
        value = {"op": op, "before": values if op == "d" else None, "after": None if op == "d" else values,
                 "ts_ms": int(time.time() * 1000),
                 "source": {"company": self.slug, "db": self.database, "schema": t.schema, "table": t.snake,
                            "snapshot": op == "r", "batch_id": batch_id, "seq": seq}}
        return t, key, value


# ---------- producers ----------

class KafkaSink:
    """Idempotent producer (acks=all), keyed by primary key; a delete is followed by a tombstone."""

    def __init__(self, internal, slug):
        self.slug = slug
        self.p = Producer({"bootstrap.servers": internal, "enable.idempotence": True, "acks": "all",
                           "linger.ms": 20, "compression.type": "lz4", "partitioner": "murmur2_random",
                           "client.id": f"control-tower-{slug}"})
        self.sent = self.failed = 0
        self.error = None

    def _done(self, err, msg):
        if err:
            self.failed += 1
            self.error = str(err)
        else:
            self.sent += 1

    def send(self, t, key, value):
        topic = topic_name(self.slug, t)
        k = json.dumps(key, separators=(",", ":")).encode()
        headers = [("op", value["op"].encode()), ("table", t.snake.encode())]
        self._produce(topic, k, json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode(), headers)
        if value["op"] == "d":
            self._produce(topic, k, None, [("op", b"tombstone"), ("table", t.snake.encode())])

    def _produce(self, topic, key, value, headers):
        while True:
            try:
                self.p.produce(topic, key=key, value=value, headers=headers, on_delivery=self._done)
                break
            except BufferError:   # local queue full: let it drain
                self.p.poll(0.1)
        self.p.poll(0)

    def flush(self):
        left = self.p.flush(30)
        if left or self.failed:
            raise KafkaException(f"Kafka didn't accept {left + self.failed} messages: {self.error or 'timed out'}")


class SqsSink:
    """SendMessageBatch, 10 messages per call, over 8 lanes that send in parallel. Each lane sends its batches one at
    a time. Standard queue: messages take turns across lanes. FIFO queue: MessageGroupId is <table>:<pk> and a group
    always uses the same lane, so changes to a row arrive in order; MessageDeduplicationId is unique per message."""

    LANES = 8

    def __init__(self, url, fifo, run_id):
        self.url, self.fifo, self.run_id = url, fifo, run_id
        self.bufs = [[] for _ in range(self.LANES)]
        self.pools = [ThreadPoolExecutor(max_workers=1) for _ in range(self.LANES)]
        self.futures = []
        self.turn = 0
        self.last_drain = time.time()
        self.sent = 0
        self.lock = threading.Lock()

    def send(self, t, key, value):
        body = json.dumps(value, separators=(",", ":"), ensure_ascii=False)
        entry = {"MessageBody": body, "MessageAttributes": {
            "table": {"DataType": "String", "StringValue": t.snake},
            "op": {"DataType": "String", "StringValue": value["op"]}}}
        if self.fifo:
            group = f"{t.snake}:{next(iter(key.values()))}"
            entry["MessageGroupId"] = group
            entry["MessageDeduplicationId"] = f"{self.run_id}-{value['source']['seq']}"
            lane = zlib.crc32(group.encode()) % self.LANES
        else:
            lane = self.turn = (self.turn + 1) % self.LANES
        buf = self.bufs[lane]
        entry["Id"] = str(len(buf))
        buf.append(entry)
        if len(buf) == 10:
            self._submit(lane)

    def _submit(self, lane):
        self.futures.append(self.pools[lane].submit(self._send, self.bufs[lane]))
        self.bufs[lane] = []
        if len(self.futures) > 64:   # don't queue up unbounded work
            self._wait(self.futures[:32])
            self.futures = self.futures[32:]

    def drain(self):
        self.last_drain = time.time()
        for lane, buf in enumerate(self.bufs):
            if buf:
                self._submit(lane)

    def drain_if_stale(self, max_age=0.2):
        """Send part-filled batches once they've waited max_age seconds, so slow streams still deliver promptly
        while fast ones keep sending full batches of 10."""
        if time.time() - self.last_drain >= max_age:
            self.drain()

    def _send(self, entries):
        for attempt in range(6):
            r = sqs.send_message_batch(QueueUrl=self.url, Entries=entries)
            failed = {f["Id"] for f in r.get("Failed", [])}
            with self.lock:
                self.sent += len(entries) - len(failed)
            entries = [e for e in entries if e["Id"] in failed]
            if not entries:
                return
            time.sleep(0.2 * (attempt + 1))
        raise RuntimeError(f"SQS kept refusing {len(entries)} messages")

    @staticmethod
    def _wait(fs):
        for f in fs:
            f.result()

    def flush(self):
        self.drain()
        self._wait(self.futures)
        self.futures = []

    def close(self):
        self.flush()
        for pool in self.pools:
            pool.shutdown()


# ---------- Kinesis Data Streams ----------
# One stream per company, <company>-changes, with 2 shards. The partition key is <table>:<id>, so every change to a
# row goes to the same shard, in order. Records are the same change events as in Kafka and SQS.

def kinesis_name(slug):
    return f"{slug}-changes"


def kinesis_summary(name):
    try:
        return kinesis.describe_stream_summary(StreamName=name)["StreamDescriptionSummary"]
    except ClientError as e:
        if e.response["Error"]["Code"] == "ResourceNotFoundException":
            return None
        raise


def _wait_kinesis(name, active=True, wait=60):
    deadline = time.time() + wait
    while time.time() < deadline:
        s = kinesis_summary(name)
        if (active and s and s["StreamStatus"] == "ACTIVE") or (not active and s is None):
            return s
        time.sleep(0.5)
    raise NotReady(f"The Kinesis stream {name} isn't {'ready' if active else 'deleted'} yet. Try again in a minute.")


def create_kinesis(name):
    kinesis.create_stream(StreamName=name, ShardCount=KINESIS_SHARDS, StreamModeDetails={"StreamMode": "PROVISIONED"})
    _wait_kinesis(name)
    kinesis.increase_stream_retention_period(StreamName=name, RetentionPeriodHours=KINESIS_RETENTION_HOURS)


def recreate_kinesis(name):
    """Empty a stream the only way Kinesis allows: delete it and create it again."""
    kinesis.delete_stream(StreamName=name, EnforceConsumerDeletion=True)
    _wait_kinesis(name, active=False)
    create_kinesis(name)


def kinesis_shards(name):
    return [s["ShardId"] for s in kinesis.list_shards(StreamName=name)["Shards"]]


def _iterator(name, shard, after=None, kind="TRIM_HORIZON", ts=None):
    if after:
        return kinesis.get_shard_iterator(StreamName=name, ShardId=shard, ShardIteratorType="AFTER_SEQUENCE_NUMBER",
                                          StartingSequenceNumber=after)["ShardIterator"]
    kw = {"Timestamp": ts} if kind == "AT_TIMESTAMP" else {}
    return kinesis.get_shard_iterator(StreamName=name, ShardId=shard, ShardIteratorType=kind, **kw)["ShardIterator"]


def read_shard(name, shard, after=None, limit=None, kind="TRIM_HORIZON", ts=None):
    """Records of a shard after a sequence number (or from kind), up to limit. Returns (records, millis behind)."""
    it, out, behind = _iterator(name, shard, after, kind, ts), [], 0
    while it and (limit is None or len(out) < limit):
        r = kinesis.get_records(ShardIterator=it, Limit=min(10000, limit - len(out)) if limit else 10000)
        out += r["Records"]
        behind = r.get("MillisBehindLatest", 0)
        it = r.get("NextShardIterator")
        if not r["Records"] and behind == 0:
            break
    return out, behind


def _record(r, shard):
    try:
        v = json.loads(r["Data"])
    except ValueError:
        v = r["Data"].decode(errors="replace")
    return {"shard": shard, "sequence_number": r["SequenceNumber"], "partition_key": r["PartitionKey"],
            "arrived": r["ApproximateArrivalTimestamp"].isoformat() if r.get("ApproximateArrivalTimestamp") else None,
            "data": v}


def peek_kinesis(name, n=5):
    """The newest n records across the shards, newest first. Looks back 1 minute, then 1 hour, then everything."""
    for back in (60, 3600, None):
        got = []
        for shard in kinesis_shards(name):
            recs, _ = read_shard(name, shard, kind="AT_TIMESTAMP" if back else "TRIM_HORIZON",
                                 ts=time.time() - back if back else None)
            got += [(r, shard) for r in recs[-n:]]
        if len(got) >= n or back is None:
            got.sort(key=lambda x: (x[0]["ApproximateArrivalTimestamp"], int(x[0]["SequenceNumber"])), reverse=True)
            return [_record(r, s) for r, s in got[:n]]


class KinesisSink:
    """PutRecords, up to 500 records per call, partition key <table>:<id>. Failed records are sent again, in order."""

    def __init__(self, name):
        self.name, self.buf, self.sent = name, [], 0
        self.last = time.time()

    def send(self, t, key, value):
        self.buf.append({"Data": json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode(),
                         "PartitionKey": f"{t.snake}:{next(iter(key.values()))}"})
        if len(self.buf) == 500:
            self.flush()

    def drain_if_stale(self, max_age=0.2):
        """Send a part-filled batch once it has waited max_age seconds (fast streams keep sending full batches)."""
        if self.buf and time.time() - self.last >= max_age:
            self.flush()

    def flush(self):
        self.last = time.time()
        recs, self.buf = self.buf, []
        for attempt in range(6):
            if not recs:
                return
            r = kinesis.put_records(StreamName=self.name, Records=recs)
            failed = [rec for rec, res in zip(recs, r["Records"]) if res.get("ErrorCode")]
            self.sent += len(recs) - len(failed)
            recs = failed
            if recs:
                time.sleep(0.2 * (attempt + 1))
        raise RuntimeError(f"Kinesis kept refusing {len(recs)} records")


# Sample consumer, the way the Kinesis Client Library (KCL) works: a lease table in DynamoDB holds one item per
# shard with the checkpoint (the last sequence number processed). Lag is measured in time: MillisBehindLatest.

def kcl_table(slug):
    return f"{slug}-kinesis-sample-consumer"


def _lease_table(table):
    try:
        ddb.describe_table(TableName=table)
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceNotFoundException":
            raise
        ddb.create_table(TableName=table, BillingMode="PAY_PER_REQUEST",
                         AttributeDefinitions=[{"AttributeName": "leaseKey", "AttributeType": "S"}],
                         KeySchema=[{"AttributeName": "leaseKey", "KeyType": "HASH"}])
        ddb.get_waiter("table_exists").wait(TableName=table)


def _leases(table):
    try:
        items = ddb.scan(TableName=table, ConsistentRead=True).get("Items", [])
    except ClientError:
        return {}
    return {i["leaseKey"]["S"]: {"checkpoint": i.get("checkpoint", {}).get("S"),
                                 "counter": int(i.get("leaseCounter", {}).get("N", "0"))} for i in items}


def consume_kinesis(name, table, max_n=100):
    """Read the next records after each shard's checkpoint (shard by shard, up to max_n in all), then checkpoint."""
    _lease_table(table)
    leases = _leases(table)
    got, shards = [], []
    for shard in kinesis_shards(name):
        lease = leases.get(shard, {})
        cp = lease.get("checkpoint")
        recs, behind = read_shard(name, shard, after=cp, limit=max(0, max_n - len(got))) if len(got) < max_n else ([], None)
        if recs:
            cp = recs[-1]["SequenceNumber"]
            ddb.put_item(TableName=table, Item={
                "leaseKey": {"S": shard}, "checkpoint": {"S": cp}, "leaseOwner": {"S": "control-tower-sample"},
                "leaseCounter": {"N": str(lease.get("counter", 0) + 1)}, "updated": {"S": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}})
        left, behind_now = read_shard(name, shard, after=cp, limit=20000) if cp else read_shard(name, shard, limit=20000)
        shards.append({"shard": shard, "read": len(recs), "checkpoint": cp, "left": len(left),
                       "millis_behind": behind_now if left else 0})
        got += [(r, shard) for r in recs]
    by_table = {}
    for r, _ in got:
        try:
            v = json.loads(r["Data"])
            t, op = v["source"]["table"], v["op"]
        except (ValueError, KeyError, TypeError):
            t, op = "other", "other"
        by_table.setdefault(t, {}).setdefault(op, 0)
        by_table[t][op] += 1
    return {"lease_table": table, "read": len(got), "by_table": by_table, "shards": shards,
            "left": sum(s["left"] for s in shards), "last": _record(*got[-1]) if got else None}


def reset_kinesis_consumer(table):
    try:
        ddb.delete_table(TableName=table)
        ddb.get_waiter("table_not_exists").wait(TableName=table)
    except ClientError as e:
        if e.response["Error"]["Code"] != "ResourceNotFoundException":
            raise


def archive_kinesis_to_s3(name, bucket, tables, fmts, checkpoints, progress=None):
    """Kinesis -> S3, like Amazon Data Firehose: read each shard after its checkpoint, write the change events as
    files per table, date and hour, then return the new checkpoints (saved by the caller only after the files are in
    S3). Key: kinesis/<format>/<table>/date=YYYY-MM-DD/hour=HH/<table>+<shard>+<first sequence number>.<ext>"""
    files, records, other, new = [], 0, 0, dict(checkpoints)
    for shard in kinesis_shards(name):
        recs, _ = read_shard(name, shard, after=checkpoints.get(shard))
        if not recs:
            continue
        groups, skipped = {}, 0
        for r in recs:
            try:
                v = json.loads(r["Data"])
            except ValueError:
                v = None
            if not (isinstance(v, dict) and "op" in v and "source" in v and v["source"].get("table") in tables):
                skipped += 1
                continue
            t = time.gmtime(v.get("ts_ms", 0) / 1000)
            key = (v["source"]["table"], time.strftime("%Y-%m-%d", t), time.strftime("%H", t))
            groups.setdefault(key, [r["SequenceNumber"], []])[1].append(v)
        for (table, day, hour), (first, events) in sorted(groups.items()):
            for i in range(0, len(events), ARCHIVE_ROWS_PER_FILE):
                _write_events(bucket, f"{KINESIS_ARCHIVE_PREFIX}/{{fmt}}/{table}/date={day}/hour={hour}/"
                                      f"{table}+{shard}+{first}{'-' + str(i) if i else ''}", tables[table],
                              events[i:i + ARCHIVE_ROWS_PER_FILE], fmts, files)
        records += len(recs) - skipped
        other += skipped
        new[shard] = recs[-1]["SequenceNumber"]
        if progress:
            progress(records)
    return {"records": records, "skipped": other, "files": len(files), "bytes": sum(f["bytes"] for f in files),
            "keys": [f["key"] for f in files[-5:]], "checkpoints": new}


def kinesis_lag(name, checkpoints):
    """Records not archived yet (counted by reading after each checkpoint, capped at 20,000 per shard)."""
    return sum(len(read_shard(name, s, after=checkpoints.get(s), limit=20000)[0]) for s in kinesis_shards(name))
