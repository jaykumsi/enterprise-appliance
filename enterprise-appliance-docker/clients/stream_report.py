"""Count the change events that the AWS Control Tower page has published to Kafka (Amazon MSK), SQS and Kinesis.

Read-only by default: nothing is deleted, no consumer group is created, and no checkpoint is saved.

    pip install boto3 confluent-kafka
    python stream_report.py                          # every company found
    python stream_report.py healthcare-amerimed      # one company
    python stream_report.py healthcare-amerimed --show 3          # also print the 3 newest events per topic/stream
    python stream_report.py healthcare-amerimed --offsets-only    # Kafka counts from offsets, without reading
    python stream_report.py healthcare-amerimed --sqs-consume 10  # receive AND DELETE 10 messages (a real consumer)

boto3 talks to AWS service APIs: MSK (find the cluster and its brokers), SQS and Kinesis. Reading Kafka messages
needs a Kafka client, because Kafka has its own protocol; this script uses confluent-kafka for that.

The Control Tower page's "Run stream report" link runs the same code (report()) in the control-tower-api container.
"""
import argparse
import json
import os
import re
from collections import Counter, defaultdict

import boto3
from botocore.config import Config

ENDPOINT = os.environ.get("AWS_ENDPOINT_URL", "http://localhost:4566")   # Floci; drop for real AWS
REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
CLUSTER = os.environ.get("MSK_CLUSTER_NAME", "tinitiate-msk")
OPS = {"r": "snapshot", "c": "insert", "u": "update", "d": "delete"}


def client(service):
    return boto3.client(service, endpoint_url=ENDPOINT, region_name=REGION,
                        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID", "test"),
                        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY", "test"),
                        config=Config(retries={"max_attempts": 3}))


def ops_dict(c):
    return {name: c.get(op, 0) for op, name in OPS.items()}


def short(event):
    """One line per change event: op, table, primary key, seq."""
    if event is None:
        return "tombstone (null value: lets compaction drop the key)"
    row = event.get("after") or event.get("before") or {}
    pk = next(iter(row.items()), ("?", "?"))
    src = event.get("source", {})
    return f"{OPS.get(event.get('op'), event.get('op'))} {src.get('table')} {pk[0]}={pk[1]} seq={src.get('seq')}"


# ---------------------------------------------------------------- Kafka (Amazon MSK)

def kafka_data(companies, show=0, offsets_only=False, bootstrap=None):
    out = {"cluster": CLUSTER, "state": None, "bootstrap": None, "companies": {}, "error": None}
    msk = client("kafka")
    clusters = [c for c in msk.list_clusters_v2()["ClusterInfoList"] if c["ClusterName"] == CLUSTER]
    if not clusters:
        out["error"] = f"Cluster {CLUSTER} doesn't exist yet. Select Create Kafka topics on the Control Tower page."
        return out
    out["state"] = clusters[0]["State"]
    if out["state"] != "ACTIVE":
        out["error"] = f"Cluster {CLUSTER} is {out['state'].lower()}."
        return out
    brokers = msk.get_bootstrap_brokers(ClusterArn=clusters[0]["ClusterArn"])["BootstrapBrokerString"].split(",")
    # The cluster lists an address for containers and one for your machine (localhost).
    out["bootstrap"] = bootstrap = (bootstrap or os.environ.get("KAFKA_BOOTSTRAP")
                                    or next((b for b in brokers if b.startswith("localhost")), brokers[0]))

    from confluent_kafka import Consumer, KafkaError, TopicPartition, OFFSET_BEGINNING

    # assign() + no commits: reads without joining or creating a consumer group.
    consumer = Consumer({"bootstrap.servers": bootstrap, "group.id": "stream-report-readonly",
                         "enable.auto.commit": False, "enable.partition.eof": True})
    try:
        topics = consumer.list_topics(timeout=10).topics
        for name in sorted(topics):
            company = name.split(".")[0]
            if name.startswith("__") or name.count(".") != 2 or (companies and company not in companies):
                continue
            marks = {p: consumer.get_watermark_offsets(TopicPartition(name, p), timeout=10)
                     for p in sorted(topics[name].partitions)}
            t = {"topic": name, "table": name.split(".")[2], "messages": sum(hi - lo for lo, hi in marks.values()),
                 "partitions": {str(p): hi - lo for p, (lo, hi) in marks.items()}, "ops": None, "tombstones": None,
                 "newest": []}
            if not offsets_only:
                ops, tombstones, seen = Counter(), 0, []
                open_parts = {p for p, (lo, hi) in marks.items() if hi > lo}
                if open_parts:
                    consumer.assign([TopicPartition(name, p, OFFSET_BEGINNING) for p in open_parts])
                while open_parts:
                    for m in consumer.consume(1000, timeout=0.5):   # returns after 0.5 s, or sooner with 1,000
                        if m.error():
                            if m.error().code() == KafkaError._PARTITION_EOF:
                                open_parts.discard(m.partition())
                                continue
                            raise RuntimeError(str(m.error()))
                        event = json.loads(m.value()) if m.value() is not None else None
                        if event is None:
                            tombstones += 1
                        else:
                            ops[event["op"]] += 1
                        seen.append((m.timestamp()[1], m.partition(), m.offset(), event))
                        if m.offset() + 1 >= marks[m.partition()][1]:
                            open_parts.discard(m.partition())
                consumer.unassign()
                t["ops"], t["tombstones"] = ops_dict(ops), tombstones
                t["newest"] = [{"partition": p, "offset": o, "event": e, "text": short(e)}
                               for _, p, o, e in sorted(seen, key=lambda x: x[0])[-show:]] if show else []
            c = out["companies"].setdefault(company, {"topics": [], "messages": 0})
            c["topics"].append(t)
            c["messages"] += t["messages"]
    finally:
        consumer.close()
    return out


# ---------------------------------------------------------------- Amazon SQS

def sqs_data(companies):
    sqs = client("sqs")
    out = {}
    for n in sorted(u.rsplit("/", 1)[1] for u in sqs.list_queues().get("QueueUrls", [])):
        m = re.match(r"(.+?)-(changes|landing-events)", n)
        if not m or (companies and m.group(1) not in companies):
            continue
        url = sqs.get_queue_url(QueueName=n)["QueueUrl"]
        a = sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["All"])["Attributes"]
        kind = "dead-letter" if "-dlq" in n else "FIFO" if n.endswith(".fifo") else \
            "S3 events" if "landing-events" in n else "standard"
        out.setdefault(m.group(1), []).append({
            "queue": n, "type": kind, "waiting": int(a.get("ApproximateNumberOfMessages", 0)),
            "in_flight": int(a.get("ApproximateNumberOfMessagesNotVisible", 0)),
            "delayed": int(a.get("ApproximateNumberOfMessagesDelayed", 0))})
    return out


def sqs_consume(name, n):
    """Receive and DELETE up to n messages, like a worker. The messages are gone afterwards."""
    sqs = client("sqs")
    url = sqs.get_queue_url(QueueName=name)["QueueUrl"]
    got, lines = 0, []
    while got < n:
        msgs = sqs.receive_message(QueueUrl=url, MaxNumberOfMessages=min(10, n - got), WaitTimeSeconds=1,
                                   MessageAttributeNames=["All"]).get("Messages", [])
        if not msgs:
            break
        lines += [short(json.loads(m["Body"])) for m in msgs]
        sqs.delete_message_batch(QueueUrl=url, Entries=[{"Id": str(i), "ReceiptHandle": m["ReceiptHandle"]}
                                                        for i, m in enumerate(msgs)])
        got += len(msgs)
    return got, lines


# ---------------------------------------------------------------- Amazon Kinesis Data Streams

def kinesis_data(companies, show=0):
    kinesis = client("kinesis")
    out = []
    for name in kinesis.list_streams()["StreamNames"]:
        company = name[: -len("-changes")]
        if not name.endswith("-changes") or (companies and company not in companies):
            continue
        summary = kinesis.describe_stream_summary(StreamName=name)["StreamDescriptionSummary"]
        s = {"stream": name, "company": company, "status": summary["StreamStatus"],
             "retention_hours": summary["RetentionPeriodHours"], "shards": [], "tables": {}, "records": 0, "newest": []}
        by_table, seen, total = defaultdict(Counter), [], Counter()
        for shard in kinesis.list_shards(StreamName=name)["Shards"]:
            # TRIM_HORIZON = the oldest record still kept. Nothing is saved, so this is read-only.
            it = kinesis.get_shard_iterator(StreamName=name, ShardId=shard["ShardId"],
                                            ShardIteratorType="TRIM_HORIZON")["ShardIterator"]
            count, ops = 0, Counter()
            while it:
                r = kinesis.get_records(ShardIterator=it, Limit=10000)
                for rec in r["Records"]:
                    event = json.loads(rec["Data"])
                    ops[event["op"]] += 1
                    by_table[event["source"]["table"]][event["op"]] += 1
                    seen.append((rec["ApproximateArrivalTimestamp"], shard["ShardId"], rec["SequenceNumber"], event))
                count += len(r["Records"])
                # Caught up: no records and no lag. (AWS can return empty pages while behind, so check both.)
                if not r["Records"] and r.get("MillisBehindLatest", 0) == 0:
                    break
                it = r.get("NextShardIterator")
            s["shards"].append({"shard": shard["ShardId"], "records": count, "ops": ops_dict(ops)})
            s["records"] += count
            total.update(ops)
        s["ops"] = ops_dict(total)
        s["tables"] = {t: {"records": sum(c.values()), "ops": ops_dict(c)} for t, c in sorted(by_table.items())}
        s["newest"] = [{"shard": sh, "sequence": sq, "event": e, "text": short(e)}
                       for _, sh, sq, e in sorted(seen, key=lambda x: x[0])[-show:]] if show else []
        out.append(s)
    return out


def report(companies=(), show=0, offsets_only=False, services=("kafka", "sqs", "kinesis"), bootstrap=None):
    """Everything as one dict (what the Control Tower page shows)."""
    companies = set(companies)
    out = {"endpoint": ENDPOINT}
    for name, fn in (("kafka", lambda: kafka_data(companies, show, offsets_only, bootstrap)),
                     ("sqs", lambda: sqs_data(companies)), ("kinesis", lambda: kinesis_data(companies, show))):
        if name in services:
            try:
                out[name] = fn()
            except Exception as e:  # noqa: BLE001 - report what failed, keep the other services
                out[name] = {"error": f"{type(e).__name__}: {e}"}
    return out


# ---------------------------------------------------------------- printing

def table(rows, headers):
    """Print rows as an aligned text table."""
    rows = [[f"{c:,}" if isinstance(c, int) else str(c) for c in r] for r in rows]
    widths = [max(len(h), *(len(r[i]) for r in rows)) if rows else len(h) for i, h in enumerate(headers)]
    line = lambda cs: "  ".join(c.rjust(w) if i else c.ljust(w) for i, (c, w) in enumerate(zip(cs, widths)))
    print("  " + line(headers))
    print("  " + "  ".join("-" * w for w in widths))
    for r in rows:
        print("  " + line(r))


def cells(ops):
    return [ops[n] for n in OPS.values()]


def print_report(r):
    if "kafka" in r:
        k = r["kafka"]
        print("\n=== Kafka (Amazon MSK) ===")
        if k.get("error"):
            print("  " + k["error"])
        else:
            print(f"  Cluster {k['cluster']} ({k['state']}), bootstrap servers {k['bootstrap']}")
            if not k["companies"]:
                print("  No Control Tower topics found.")
        for company, c in k.get("companies", {}).items():
            print(f"\n  {company}: {len(c['topics'])} topics, {c['messages']:,} messages")
            for t in c["topics"]:
                for n in t["newest"]:
                    print(f"    {t['topic']} partition {n['partition']} offset {n['offset']}: {n['text']}")
            parts = lambda t: " ".join(f"p{p}:{n}" for p, n in t["partitions"].items())
            if c["topics"][0]["ops"] is None:
                table([[t["topic"], t["messages"], parts(t)] for t in c["topics"]] + [["TOTAL", c["messages"], ""]],
                      ["topic", "messages", "per partition"])
            else:
                total = Counter()
                for t in c["topics"]:
                    total.update(t["ops"])
                rows = [[t["topic"], t["messages"], *cells(t["ops"]), t["tombstones"], parts(t)] for t in c["topics"]]
                rows.append(["TOTAL", c["messages"], *cells(total), sum(t["tombstones"] for t in c["topics"]), ""])
                table(rows, ["topic", "messages", *OPS.values(), "tombstone", "per partition"])
    if "sqs" in r:
        print("\n=== Amazon SQS ===")
        q = r["sqs"]
        if "error" in q:
            print("  " + q["error"])
        elif not q:
            print("  No Control Tower queues found.")
        for company, queues in ({} if "error" in q else q).items():
            print(f"\n  {company}: {len(queues)} queues")
            table([[x["queue"], x["type"], x["waiting"], x["in_flight"], x["delayed"]] for x in queues],
                  ["queue", "type", "waiting", "in flight", "delayed"])
        print("\n  SQS has no read-only receive: receiving a message counts as a delivery try (3 tries move it to the "
              "dead-letter queue),\n  so this report only shows counts. Use --sqs-consume N to receive and delete N messages.")
    if "kinesis" in r:
        print("\n=== Amazon Kinesis Data Streams ===")
        ks = r["kinesis"]
        if isinstance(ks, dict):
            print("  " + ks["error"])
            ks = []
        elif not ks:
            print("  No Control Tower streams found.")
        for s in ks:
            print(f"\n  {s['stream']}: {s['status']}, {len(s['shards'])} shards, kept {s['retention_hours']} hours, "
                  f"{s['records']:,} records")
            table([[x["shard"], x["records"], *cells(x["ops"])] for x in s["shards"]] +
                  [["TOTAL", s["records"], *cells(s["ops"])]], ["shard", "records", *OPS.values()])
            print()
            table([[t, x["records"], *cells(x["ops"])] for t, x in s["tables"].items()],
                  ["table", "records", *OPS.values()])
            for n in s["newest"]:
                print(f"    {n['shard']} seq ...{n['sequence'][-8:]}: {n['text']}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("companies", nargs="*", help="company slugs, for example healthcare-amerimed (default: all)")
    p.add_argument("--show", type=int, default=0, metavar="N", help="print the N newest events per topic and stream")
    p.add_argument("--offsets-only", action="store_true", help="Kafka: count from offsets without reading messages")
    p.add_argument("--sqs-consume", type=int, default=0, metavar="N",
                   help="receive AND DELETE N messages from each company's <company>-changes queue")
    p.add_argument("--only", choices=["kafka", "sqs", "kinesis"], action="append", help="report only these services")
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    a = p.parse_args()
    r = report(a.companies, a.show, a.offsets_only, a.only or ("kafka", "sqs", "kinesis"))
    if a.json:
        print(json.dumps(r, indent=2, default=str))
    else:
        print(f"AWS endpoint {r['endpoint']} ({REGION})")
        print_report(r)
    if a.sqs_consume:
        sqs = r.get("sqs")
        found = list(sqs) if isinstance(sqs, dict) and "error" not in sqs else []
        for company in a.companies or found:
            got, lines = sqs_consume(f"{company}-changes", a.sqs_consume)
            print(f"\n  Received and deleted {got} messages from {company}-changes:")
            for line in lines:
                print("    " + line)


if __name__ == "__main__":
    main()
