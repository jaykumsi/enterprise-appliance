import sys; sys.path.insert(0, __file__.rsplit("solutions", 1)[0])  # noqa: E702
from bank import Topic, B, I, A, E

T = Topic("S3", "57 · Amazon S3 with boto3 (Upload and Download)", "python-libraries/s3-download-and-upload",
          "Subtopics: creating an S3 client, uploading and downloading files (`upload_file`, `download_file`, `put_object`, "
          "`get_object`), listing objects with pagination, prefixes as folders, metadata, deleting and copying, presigned URLs, "
          "encryption, multipart transfers and error handling. Install: `pip install boto3`.\n\n"
          "Credentials come from the standard AWS chain (environment variables, `~/.aws/credentials` or an IAM role) — never "
          "from code. Answers marked not executed need a real bucket (`AMERIMED_BUCKET`). Most answers run offline with "
          "`botocore.stub.Stubber`, which returns canned AWS responses, or with operations that need no network "
          "(presigned URLs). The helper `offline_client()` builds a client with dummy credentials.", requires=["boto3"])


def offline_client():
    """An S3 client with dummy credentials for offline examples (helper used by the answers)."""
    import boto3
    from botocore.config import Config
    return boto3.client("s3", region_name="us-east-1", aws_access_key_id="testing", aws_secret_access_key="testing",
                        config=Config(signature_version="s3v4"))


def streaming_body(data):
    """Wrap bytes as a botocore StreamingBody, as returned by get_object (helper used by the answers)."""
    import io
    from botocore.response import StreamingBody
    return StreamingBody(io.BytesIO(data), len(data))


# ---------------- Beginner ----------------
@T.q(B, "Creating a client", """
Create an S3 client with `boto3.client("s3", region_name="us-east-1")` and print its region and the service name. (No network needed.)""")
def _():
    s3 = offline_client()
    print(s3.meta.region_name, s3.meta.service_model.service_name)

@T.q(B, "Uploading a file", """
Upload `census.csv` to `s3://$AMERIMED_BUCKET/reports/2024/03/census.csv` with `upload_file`.""", run=False)
def _():
    import os
    import boto3
    with open("census.csv", "w") as f:
        f.write("ward,count\nICU,5\nER,8\n")
    s3 = boto3.client("s3")
    s3.upload_file("census.csv", os.environ["AMERIMED_BUCKET"], "reports/2024/03/census.csv")

@T.q(B, "Downloading a file", """
Download the same object to a local file `census_copy.csv` with `download_file` and print its first line.""", run=False)
def _():
    import os
    import boto3
    boto3.client("s3").download_file(os.environ["AMERIMED_BUCKET"], "reports/2024/03/census.csv", "census_copy.csv")
    print(open("census_copy.csv").readline().strip())

@T.q(B, "put_object (stubbed)", """
Upload bytes with `put_object(Bucket, Key, Body)` using a `Stubber` that expects the call and returns an ETag. Print the ETag from the response.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("put_object", {"ETag": '"9b2cf535f27731c974343645a3985328"'},
                          {"Bucket": "amerimed-reports", "Key": "notes/101.txt", "Body": b"BP 128/82"})
        resp = s3.put_object(Bucket="amerimed-reports", Key="notes/101.txt", Body=b"BP 128/82")
    print(resp["ETag"])

@T.q(B, "get_object (stubbed)", """
Read an object's content with `get_object` (stubbed to return a StreamingBody) and decode it as text.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("get_object", {"Body": streaming_body(b"ward,count\nICU,5\n"), "ContentLength": 17},
                          {"Bucket": "amerimed-reports", "Key": "census.csv"})
        body = s3.get_object(Bucket="amerimed-reports", Key="census.csv")["Body"].read().decode()
    print(body.splitlines())

@T.q(B, "Listing objects (stubbed)", """
List objects under the prefix `reports/2024/` with `list_objects_v2` (stubbed) and print each key and size.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("list_objects_v2", {"Contents": [{"Key": "reports/2024/01/census.csv", "Size": 120},
                                                            {"Key": "reports/2024/02/census.csv", "Size": 118}], "KeyCount": 2},
                          {"Bucket": "amerimed-reports", "Prefix": "reports/2024/"})
        resp = s3.list_objects_v2(Bucket="amerimed-reports", Prefix="reports/2024/")
    print([(o["Key"], o["Size"]) for o in resp["Contents"]])

@T.q(B, "Object keys as folders (offline)", """
S3 has no real folders. Build object keys for daily census files with a `year=YYYY/month=MM/day=DD/` layout from a date, and show how a "folder" is just a
key prefix.""")
def _():
    from datetime import date

    def census_key(d, ward):
        return f"census/year={d:%Y}/month={d:%m}/day={d:%d}/{ward.lower()}.csv"

    keys = [census_key(date(2024, 3, d), w) for d in (1, 2) for w in ("ICU", "ER")]
    print(keys[0])
    print([k for k in keys if k.startswith("census/year=2024/month=03/day=02/")])

@T.q(B, "Deleting (stubbed)", """
Delete an object with `delete_object` (stubbed, returns 204) and print the HTTP status code from `ResponseMetadata`.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("delete_object", {"ResponseMetadata": {"HTTPStatusCode": 204}},
                          {"Bucket": "amerimed-reports", "Key": "tmp/old.csv"})
        resp = s3.delete_object(Bucket="amerimed-reports", Key="tmp/old.csv")
    print(resp["ResponseMetadata"]["HTTPStatusCode"])

@T.q(B, "Missing objects (stubbed)", """
Handle a missing key: stub a `NoSuchKey` client error for `get_object` and catch `botocore.exceptions.ClientError`, printing the error code.""")
def _():
    from botocore.exceptions import ClientError
    from botocore.stub import Stubber
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_client_error("get_object", service_error_code="NoSuchKey", service_message="The specified key does not exist.",
                              http_status_code=404)
        try:
            s3.get_object(Bucket="amerimed-reports", Key="missing.csv")
        except ClientError as e:
            print(e.response["Error"]["Code"], e.response["ResponseMetadata"]["HTTPStatusCode"])

@T.q(B, "Presigned URL (offline)", """
Generate a presigned GET URL valid for 15 minutes for `reports/2024/03/census.csv` (no network needed) and print the parts that matter (host, path,
`X-Amz-Expires`).""")
def _():
    from urllib.parse import parse_qs, urlparse
    s3 = offline_client()
    url = s3.generate_presigned_url("get_object", Params={"Bucket": "amerimed-reports", "Key": "reports/2024/03/census.csv"}, ExpiresIn=900)
    parts = urlparse(url)
    print(parts.netloc, parts.path, parse_qs(parts.query)["X-Amz-Expires"])

@T.q(B, "Metadata on upload (stubbed)", """
Upload a CSV with `ContentType="text/csv"` and custom metadata (`Metadata={"source": "ehr", "patient-count": "8"}`), stubbing the call and checking the exact
parameters were sent.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    params = {"Bucket": "amerimed-reports", "Key": "exports/patients.csv", "Body": b"id,name\n", "ContentType": "text/csv",
              "Metadata": {"source": "ehr", "patient-count": "8"}}
    with Stubber(s3) as stub:
        stub.add_response("put_object", {"ETag": '"abc"'}, params)
        s3.put_object(**params)
        stub.assert_no_pending_responses()
    print("put_object called with expected parameters")

@T.q(B, "head_object (stubbed)", """
Check if an object exists and read its size and last-modified time with `head_object` (stubbed).""")
def _():
    from datetime import datetime, timezone
    from botocore.stub import Stubber
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("head_object", {"ContentLength": 2048, "LastModified": datetime(2024, 3, 1, 8, 0, tzinfo=timezone.utc),
                                          "ContentType": "text/csv"}, {"Bucket": "amerimed-reports", "Key": "census.csv"})
        head = s3.head_object(Bucket="amerimed-reports", Key="census.csv")
    print(head["ContentLength"], head["LastModified"].isoformat(), head["ContentType"])

@T.q(B, "Credentials safety (offline)", """
Show where boto3 looks for credentials and print the credential provider names in the default chain (no secrets printed). Explain in a comment why
hard-coding keys in code is dangerous.""")
def _():
    import botocore.session
    resolver = botocore.session.get_session().get_component("credential_provider")
    print([p.METHOD for p in resolver.providers][:6])
    # keys in code end up in git history, logs and screenshots; use env vars, profiles or IAM roles instead

@T.q(B, "Uploading in-memory data (stubbed)", """
Generate a CSV of CLAIMS in memory (`io.StringIO`) and upload it with `put_object` (stubbed), without writing a local file.""")
def _():
    import csv
    import io
    from botocore.stub import ANY, Stubber
    from amerimed import CLAIMS
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(CLAIMS[0]))
    w.writeheader()
    w.writerows(CLAIMS)
    body = buf.getvalue().encode()
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("put_object", {"ETag": '"x"'}, {"Bucket": "amerimed-reports", "Key": "claims/claims.csv", "Body": ANY})
        s3.put_object(Bucket="amerimed-reports", Key="claims/claims.csv", Body=body)
    print(len(body.splitlines()), "lines uploaded")

@T.q(B, "Resource API", """
Use the higher-level resource API: `boto3.resource("s3").Bucket(name)` to upload a file and iterate `bucket.objects.filter(Prefix=...)`.""", run=False)
def _():
    import os
    import boto3
    bucket = boto3.resource("s3").Bucket(os.environ["AMERIMED_BUCKET"])
    bucket.upload_file("census.csv", "reports/census.csv")
    for obj in bucket.objects.filter(Prefix="reports/"):
        print(obj.key, obj.size)

# ---------------- Intermediate ----------------
@T.q(I, "Pagination (stubbed)", """
`list_objects_v2` returns at most 1,000 keys per call. Use a paginator (`s3.get_paginator("list_objects_v2")`) over two stubbed pages and count all keys.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("list_objects_v2", {"Contents": [{"Key": f"scans/{i}.pdf", "Size": 100} for i in range(3)],
                                              "IsTruncated": True, "NextContinuationToken": "tok1"},
                          {"Bucket": "amerimed-scans", "Prefix": "scans/"})
        stub.add_response("list_objects_v2", {"Contents": [{"Key": f"scans/{i}.pdf", "Size": 100} for i in range(3, 5)], "IsTruncated": False},
                          {"Bucket": "amerimed-scans", "Prefix": "scans/", "ContinuationToken": "tok1"})
        keys = [o["Key"] for page in s3.get_paginator("list_objects_v2").paginate(Bucket="amerimed-scans", Prefix="scans/")
                for o in page.get("Contents", [])]
    print(len(keys), keys[-1])

@T.q(I, "Folder listing with Delimiter (stubbed)", """
List only the "subfolders" of `census/year=2024/` using `Delimiter="/"` (CommonPrefixes), stubbed.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("list_objects_v2", {"CommonPrefixes": [{"Prefix": "census/year=2024/month=01/"},
                                                                  {"Prefix": "census/year=2024/month=02/"}], "KeyCount": 2},
                          {"Bucket": "amerimed-reports", "Prefix": "census/year=2024/", "Delimiter": "/"})
        resp = s3.list_objects_v2(Bucket="amerimed-reports", Prefix="census/year=2024/", Delimiter="/")
    print([p["Prefix"] for p in resp["CommonPrefixes"]])

@T.q(I, "Copy and move (stubbed)", """
"Move" an object by `copy_object` to an archive prefix and then `delete_object` the original (S3 has no rename). Stub both calls.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    src = {"Bucket": "amerimed-reports", "Key": "inbox/claims.csv"}
    with Stubber(s3) as stub:
        stub.add_response("copy_object", {"CopyObjectResult": {"ETag": '"x"'}},
                          {"Bucket": "amerimed-reports", "Key": "archive/2024/claims.csv", "CopySource": src})
        stub.add_response("delete_object", {}, src)
        s3.copy_object(Bucket="amerimed-reports", Key="archive/2024/claims.csv", CopySource=src)
        s3.delete_object(**src)
    print("moved inbox/claims.csv -> archive/2024/claims.csv")

@T.q(I, "Batch delete (stubbed)", """
Delete many keys in one request with `delete_objects` (up to 1,000 keys), stubbed; print deleted keys and any errors.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    keys = [f"tmp/{i}.csv" for i in range(3)]
    with Stubber(s3) as stub:
        stub.add_response("delete_objects", {"Deleted": [{"Key": k} for k in keys[:2]],
                                             "Errors": [{"Key": keys[2], "Code": "AccessDenied", "Message": "denied"}]},
                          {"Bucket": "amerimed-reports", "Delete": {"Objects": [{"Key": k} for k in keys], "Quiet": False}})
        resp = s3.delete_objects(Bucket="amerimed-reports", Delete={"Objects": [{"Key": k} for k in keys], "Quiet": False})
    print([d["Key"] for d in resp["Deleted"]], [(e["Key"], e["Code"]) for e in resp["Errors"]])

@T.q(I, "Server-side encryption", """
Upload PHI exports with server-side encryption (`ExtraArgs={"ServerSideEncryption": "aws:kms", "SSEKMSKeyId": ...}`) — required for patient data.""",
     run=False)
def _():
    import os
    import boto3
    boto3.client("s3").upload_file("patients.csv", os.environ["AMERIMED_BUCKET"], "phi/patients.csv",
                                   ExtraArgs={"ServerSideEncryption": "aws:kms", "SSEKMSKeyId": os.environ["AMERIMED_KMS_KEY_ID"],
                                              "ContentType": "text/csv"})

@T.q(I, "Presigned upload (offline)", """
Let a clinic upload a scan directly to S3 without AWS credentials: generate a presigned POST (`generate_presigned_post`) limited to `scans/` keys and 10 MB,
and print the URL and form field names.""")
def _():
    s3 = offline_client()
    post = s3.generate_presigned_post("amerimed-scans", "scans/101/${filename}",
                                      Conditions=[["starts-with", "$key", "scans/101/"], ["content-length-range", 1, 10 * 1024 * 1024]],
                                      ExpiresIn=600)
    print(post["url"], sorted(post["fields"]))

@T.q(I, "Download with progress", """
Download a file with a progress callback (`Callback=...`) that prints percentages, using `head_object` to get the total size first.""", run=False)
def _():
    import os
    import boto3
    s3 = boto3.client("s3")
    bucket, key = os.environ["AMERIMED_BUCKET"], "exports/encounters.csv"
    total = s3.head_object(Bucket=bucket, Key=key)["ContentLength"]
    seen = {"bytes": 0}

    def progress(n):
        seen["bytes"] += n
        print(f"{seen['bytes'] / total:.0%}")

    s3.download_file(bucket, key, "encounters.csv", Callback=progress)

@T.q(I, "Reading CSV from S3 into pandas (stubbed)", """
Read a CSV object into a pandas DataFrame from the `get_object` body (stubbed with CLAIMS data) and compute totals by payer.""")
def _():
    import csv
    import io
    import pandas as pd
    from botocore.stub import Stubber
    from amerimed import CLAIMS
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(CLAIMS[0]))
    w.writeheader()
    w.writerows(CLAIMS)
    data = buf.getvalue().encode()
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("get_object", {"Body": streaming_body(data)}, {"Bucket": "amerimed-reports", "Key": "claims.csv"})
        df = pd.read_csv(s3.get_object(Bucket="amerimed-reports", Key="claims.csv")["Body"])
    print(df.groupby("payer")["billed"].sum().to_dict())

@T.q(I, "Error handling (stubbed)", """
Write `safe_get(s3, bucket, key)` returning bytes or None for NoSuchKey, and re-raising other errors (AccessDenied). Test both with the Stubber.""")
def _():
    from botocore.exceptions import ClientError
    from botocore.stub import Stubber

    def safe_get(s3, bucket, key):
        try:
            return s3.get_object(Bucket=bucket, Key=key)["Body"].read()
        except ClientError as e:
            if e.response["Error"]["Code"] in ("NoSuchKey", "404"):
                return None
            raise

    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_client_error("get_object", "NoSuchKey", http_status_code=404)
        stub.add_client_error("get_object", "AccessDenied", http_status_code=403)
        print(safe_get(s3, "amerimed-reports", "missing.csv"))
        try:
            safe_get(s3, "amerimed-reports", "phi/secret.csv")
        except ClientError as e:
            print("re-raised:", e.response["Error"]["Code"])

@T.q(I, "Uploading a folder", """
Upload every file in a local `exports/` folder to S3, preserving the relative paths as keys and skipping hidden files.""", run=False)
def _():
    import os
    from pathlib import Path
    import boto3
    s3, bucket = boto3.client("s3"), os.environ["AMERIMED_BUCKET"]
    for path in Path("exports").rglob("*"):
        if path.is_file() and not path.name.startswith("."):
            key = "exports/" + path.relative_to("exports").as_posix()
            s3.upload_file(str(path), bucket, key)
            print("uploaded", key)

@T.q(I, "Content hashing (offline)", """
Compute the MD5 (hex and base64) of a file the way S3 uses it for single-part ETags and the `Content-MD5` header, to verify uploads.""")
def _():
    import base64
    import hashlib
    data = b"ward,count\nICU,5\nER,8\n"
    md5 = hashlib.md5(data)
    print(md5.hexdigest(), base64.b64encode(md5.digest()).decode())

@T.q(I, "Lifecycle rules (stubbed)", """
Configure a lifecycle rule that moves `exports/` objects to Glacier after 90 days and deletes them after 7 years (2555 days), stubbing
`put_bucket_lifecycle_configuration` and checking the parameters.""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    config = {"Rules": [{"ID": "archive-exports", "Filter": {"Prefix": "exports/"}, "Status": "Enabled",
                         "Transitions": [{"Days": 90, "StorageClass": "GLACIER"}], "Expiration": {"Days": 2555}}]}
    with Stubber(s3) as stub:
        stub.add_response("put_bucket_lifecycle_configuration", {}, {"Bucket": "amerimed-reports", "LifecycleConfiguration": config})
        s3.put_bucket_lifecycle_configuration(Bucket="amerimed-reports", LifecycleConfiguration=config)
    print("lifecycle rule set:", config["Rules"][0]["ID"])

@T.q(I, "Object tags (stubbed)", """
Tag an object with `classification=phi` and `retention=7y` using `put_object_tagging`, then read tags back with `get_object_tagging` (both stubbed).""")
def _():
    from botocore.stub import Stubber
    s3 = offline_client()
    tags = {"TagSet": [{"Key": "classification", "Value": "phi"}, {"Key": "retention", "Value": "7y"}]}
    with Stubber(s3) as stub:
        stub.add_response("put_object_tagging", {}, {"Bucket": "amerimed-reports", "Key": "phi/patients.csv", "Tagging": tags})
        stub.add_response("get_object_tagging", tags, {"Bucket": "amerimed-reports", "Key": "phi/patients.csv"})
        s3.put_object_tagging(Bucket="amerimed-reports", Key="phi/patients.csv", Tagging=tags)
        got = s3.get_object_tagging(Bucket="amerimed-reports", Key="phi/patients.csv")
    print({t["Key"]: t["Value"] for t in got["TagSet"]})

@T.q(I, "Retries and timeouts (offline)", """
Configure the client with `botocore.config.Config(retries={"max_attempts": 5, "mode": "adaptive"}, connect_timeout=5, read_timeout=30)` and print the
effective settings.""")
def _():
    import boto3
    from botocore.config import Config
    cfg = Config(retries={"max_attempts": 5, "mode": "adaptive"}, connect_timeout=5, read_timeout=30, region_name="us-east-1")
    s3 = boto3.client("s3", config=cfg, aws_access_key_id="testing", aws_secret_access_key="testing")
    print(s3.meta.config.retries, s3.meta.config.connect_timeout, s3.meta.config.read_timeout)

@T.q(I, "Validating keys (offline)", """
Write `safe_key(*parts)` that builds S3 keys from user-supplied parts (patient id, file name): normalise to `/` separators, strip leading slashes, reject `..`
segments and control characters, and limit length to 1,024 bytes. Test good and malicious inputs.""")
def _():
    import re

    def safe_key(*parts):
        key = "/".join(str(p).strip().replace("\\", "/").strip("/") for p in parts)
        segments = key.split("/")
        if any(s in ("", ".", "..") for s in segments):
            raise ValueError(f"unsafe key {key!r}")
        if re.search(r"[\x00-\x1f\x7f]", key) or len(key.encode()) > 1024:
            raise ValueError("invalid characters or too long")
        return key

    for parts in (("scans", 101, "ct scan.dcm"), ("scans", "101", "../../phi/patients.csv"), ("/scans", "101\\xray.png"), ("a", "b\x00c")):
        try:
            print(parts, "->", safe_key(*parts))
        except ValueError as e:
            print(parts, "->", e)

# ---------------- Advanced ----------------
@T.q(A, "Inventory report (offline)", """
Summarise a bucket listing (as returned by a paginator: dicts with Key, Size, LastModified, StorageClass) into a report: total size per top-level prefix in
human-readable units, object counts per storage class, and the oldest object. Use generated listing data.""")
def _():
    from collections import Counter, defaultdict
    from datetime import datetime, timedelta, timezone
    base = datetime(2024, 1, 1, tzinfo=timezone.utc)
    listing = [{"Key": f"{prefix}/{i}.bin", "Size": size * (i + 1), "LastModified": base + timedelta(days=i * 3),
                "StorageClass": "GLACIER" if prefix == "archive" else "STANDARD"}
               for prefix, size in (("scans", 5_000_000), ("exports", 20_000), ("archive", 50_000_000)) for i in range(4)]

    def human(n):
        for unit in ("B", "KB", "MB", "GB"):
            if n < 1024:
                return f"{n:.1f} {unit}"
            n /= 1024
        return f"{n:.1f} TB"

    sizes = defaultdict(int)
    for o in listing:
        sizes[o["Key"].split("/")[0]] += o["Size"]
    print({p: human(s) for p, s in sorted(sizes.items())})
    print(dict(Counter(o["StorageClass"] for o in listing)), min(listing, key=lambda o: o["LastModified"])["Key"])

@T.q(A, "Multipart upload settings", """
Upload a large imaging file (e.g. 500 MB) with tuned multipart settings using `boto3.s3.transfer.TransferConfig` (threshold 64 MB, chunk 16 MB, 8 threads).""",
     run=False)
def _():
    import os
    import boto3
    from boto3.s3.transfer import TransferConfig
    config = TransferConfig(multipart_threshold=64 * 1024 ** 2, multipart_chunksize=16 * 1024 ** 2, max_concurrency=8, use_threads=True)
    boto3.client("s3").upload_file("ct_scan_101.dcm", os.environ["AMERIMED_BUCKET"], "imaging/101/ct_scan.dcm", Config=config)

@T.q(A, "Manual multipart upload (stubbed)", """
Implement the low-level multipart flow (`create_multipart_upload`, `upload_part` per 5 MB chunk, `complete_multipart_upload`, and `abort_multipart_upload` on
failure) and test it with the Stubber for a 2-part upload.""")
def _():
    from botocore.stub import ANY, Stubber

    def multipart_upload(s3, bucket, key, data, part_size):
        upload_id = s3.create_multipart_upload(Bucket=bucket, Key=key)["UploadId"]
        try:
            parts = []
            for n, start in enumerate(range(0, len(data), part_size), 1):
                etag = s3.upload_part(Bucket=bucket, Key=key, UploadId=upload_id, PartNumber=n, Body=data[start:start + part_size])["ETag"]
                parts.append({"PartNumber": n, "ETag": etag})
            s3.complete_multipart_upload(Bucket=bucket, Key=key, UploadId=upload_id, MultipartUpload={"Parts": parts})
            return len(parts)
        except Exception:
            s3.abort_multipart_upload(Bucket=bucket, Key=key, UploadId=upload_id)
            raise

    s3 = offline_client()
    data = b"x" * (6 * 1024 * 1024)
    with Stubber(s3) as stub:
        stub.add_response("create_multipart_upload", {"UploadId": "u1"}, {"Bucket": "b", "Key": "k"})
        for n in (1, 2):
            stub.add_response("upload_part", {"ETag": f'"e{n}"'}, {"Bucket": "b", "Key": "k", "UploadId": "u1", "PartNumber": n, "Body": ANY})
        stub.add_response("complete_multipart_upload", {"ETag": '"final"'},
                          {"Bucket": "b", "Key": "k", "UploadId": "u1",
                           "MultipartUpload": {"Parts": [{"PartNumber": 1, "ETag": '"e1"'}, {"PartNumber": 2, "ETag": '"e2"'}]}})
        print(multipart_upload(s3, "b", "k", data, 5 * 1024 * 1024), "parts")

@T.q(A, "Sync local folder to S3 (stubbed)", """
Implement a one-way sync: list remote keys with sizes (stubbed), compare with local files (size + MD5 ETag), and upload only new/changed files. Print the plan.""")
def _():
    import hashlib
    from pathlib import Path
    from botocore.stub import Stubber
    files = {"exports/a.csv": b"id\n1\n", "exports/b.csv": b"id\n2\n", "exports/c.csv": b"id\n3\n"}
    for path, data in files.items():
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(data)
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("list_objects_v2", {"Contents": [
            {"Key": "exports/a.csv", "Size": 5, "ETag": f'"{hashlib.md5(b"id\n1\n").hexdigest()}"'},
            {"Key": "exports/b.csv", "Size": 5, "ETag": '"stale"'}]}, {"Bucket": "amerimed-reports", "Prefix": "exports/"})
        remote = {o["Key"]: o["ETag"].strip('"') for o in s3.list_objects_v2(Bucket="amerimed-reports", Prefix="exports/")["Contents"]}
    plan = []
    for path in sorted(Path("exports").glob("*.csv")):
        key, md5 = path.as_posix(), hashlib.md5(path.read_bytes()).hexdigest()
        plan.append((key, "skip" if remote.get(key) == md5 else "update" if key in remote else "upload"))
    print(plan)

@T.q(A, "Partitioned data lake writes (offline)", """
Write ENCOUNTERS as one JSON Lines object per month to keys like `lake/encounters/year=2024/month=01/part-0.jsonl`, collecting uploads in a fake client that
records `put_object` calls, then show the keys and record counts.""")
def _():
    import json
    from collections import defaultdict
    from amerimed import ENCOUNTERS

    class RecordingS3:
        def __init__(self):
            self.objects = {}

        def put_object(self, Bucket, Key, Body):
            self.objects[(Bucket, Key)] = Body

    groups = defaultdict(list)
    for e in ENCOUNTERS:
        y, m = e["date"][:4], e["date"][5:7]
        groups[(y, m)].append(e)
    s3 = RecordingS3()
    for (y, m), rows in sorted(groups.items()):
        s3.put_object(Bucket="amerimed-lake", Key=f"lake/encounters/year={y}/month={m}/part-0.jsonl",
                      Body="\n".join(json.dumps(r) for r in rows).encode())
    for (bucket, key), body in s3.objects.items():
        print(key, len(body.splitlines()))

@T.q(A, "Streaming large objects (stubbed)", """
Process a large CSV object line by line from `get_object()["Body"].iter_lines()` without loading it all into memory, counting Denied claims (stubbed body of
10,000 lines).""")
def _():
    from botocore.stub import Stubber
    lines = ["claim_id,status"] + [f"C-{i},{'Denied' if i % 10 == 0 else 'Paid'}" for i in range(10_000)]
    data = ("\n".join(lines) + "\n").encode()
    s3 = offline_client()
    with Stubber(s3) as stub:
        stub.add_response("get_object", {"Body": streaming_body(data)}, {"Bucket": "amerimed-reports", "Key": "big.csv"})
        body = s3.get_object(Bucket="amerimed-reports", Key="big.csv")["Body"]
        denied = sum(1 for line in body.iter_lines() if line.endswith(b",Denied"))
    print(denied)

@T.q(A, "Testing S3 code with a fake client (offline)", """
Design the code under test to accept an injected client, then write an in-memory `FakeS3` with `put_object`, `get_object`, `list_objects_v2` and `delete_object`
to test an `archive_old_exports(s3, bucket, before)` function that moves old keys to `archive/`.""")
def _():
    import io
    from datetime import datetime, timezone

    class FakeS3:
        def __init__(self):
            self.store = {}

        def put_object(self, Bucket, Key, Body, LastModified=None):
            self.store[(Bucket, Key)] = (Body, LastModified or datetime.now(timezone.utc))

        def get_object(self, Bucket, Key):
            return {"Body": io.BytesIO(self.store[(Bucket, Key)][0])}

        def list_objects_v2(self, Bucket, Prefix=""):
            return {"Contents": [{"Key": k, "LastModified": lm} for (b, k), (_, lm) in sorted(self.store.items())
                                 if b == Bucket and k.startswith(Prefix)]}

        def delete_object(self, Bucket, Key):
            del self.store[(Bucket, Key)]

    def archive_old_exports(s3, bucket, before):
        moved = []
        for obj in s3.list_objects_v2(Bucket=bucket, Prefix="exports/")["Contents"]:
            if obj["LastModified"] < before:
                body = s3.get_object(Bucket=bucket, Key=obj["Key"])["Body"].read()
                s3.put_object(Bucket=bucket, Key="archive/" + obj["Key"], Body=body, LastModified=obj["LastModified"])
                s3.delete_object(Bucket=bucket, Key=obj["Key"])
                moved.append(obj["Key"])
        return moved

    s3 = FakeS3()
    s3.put_object("b", "exports/jan.csv", b"1", datetime(2024, 1, 31, tzinfo=timezone.utc))
    s3.put_object("b", "exports/mar.csv", b"3", datetime(2024, 3, 31, tzinfo=timezone.utc))
    print(archive_old_exports(s3, "b", datetime(2024, 3, 1, tzinfo=timezone.utc)), sorted(k for _, k in s3.store))

@T.q(A, "Access policy (offline)", """
Write a bucket policy (as a Python dict -> JSON) that denies any upload without KMS encryption and denies non-HTTPS access, then validate it is well-formed
JSON with the expected statements.""")
def _():
    import json
    bucket = "amerimed-phi"
    policy = {
        "Version": "2012-10-17",
        "Statement": [
            {"Sid": "DenyUnencryptedUploads", "Effect": "Deny", "Principal": "*", "Action": "s3:PutObject",
             "Resource": f"arn:aws:s3:::{bucket}/*",
             "Condition": {"StringNotEquals": {"s3:x-amz-server-side-encryption": "aws:kms"}}},
            {"Sid": "DenyInsecureTransport", "Effect": "Deny", "Principal": "*", "Action": "s3:*",
             "Resource": [f"arn:aws:s3:::{bucket}", f"arn:aws:s3:::{bucket}/*"],
             "Condition": {"Bool": {"aws:SecureTransport": "false"}}},
        ],
    }
    text = json.dumps(policy, indent=2)
    print(len(text) < 20_480, [s["Sid"] for s in json.loads(text)["Statement"]])

@T.q(A, "Concurrent downloads (stubbed)", """
Download many small objects concurrently with a ThreadPoolExecutor. boto3 clients are thread-safe; Stubber responses are consumed in order, so use a lock
around the stubbed calls in this offline demo. Fetch 5 lab-result objects.""")
def _():
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from botocore.stub import ANY, Stubber
    s3 = offline_client()
    lock = threading.Lock()
    stub = Stubber(s3)
    for i in range(5):
        stub.add_response("get_object", {"Body": streaming_body(f"lab {i}".encode())}, {"Bucket": "amerimed-labs", "Key": ANY})
    stub.activate()

    def fetch(key):
        with lock:
            return s3.get_object(Bucket="amerimed-labs", Key=key)["Body"].read().decode()

    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(fetch, [f"labs/{i}.txt" for i in range(5)]))
    stub.deactivate()
    print(sorted(results))

@T.q(A, "Presigned URL expiry check (offline)", """
Parse a presigned URL's `X-Amz-Date` and `X-Amz-Expires` to compute when it expires, and write `is_expired(url, now)`; test with fixed times.""")
def _():
    from datetime import datetime, timedelta, timezone
    from urllib.parse import parse_qs, urlparse
    s3 = offline_client()
    url = s3.generate_presigned_url("get_object", Params={"Bucket": "amerimed-reports", "Key": "x.csv"}, ExpiresIn=600)

    def expires_at(url):
        q = parse_qs(urlparse(url).query)
        signed = datetime.strptime(q["X-Amz-Date"][0], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        return signed + timedelta(seconds=int(q["X-Amz-Expires"][0]))

    def is_expired(url, now):
        return now >= expires_at(url)

    exp = expires_at(url)
    print(is_expired(url, exp - timedelta(seconds=1)), is_expired(url, exp))

@T.q(A, "Event-driven processing (offline)", """
Parse a sample S3 event notification (as Lambda would receive when a claims file lands in `inbox/`), extract bucket/key/size, URL-decode the key and
route by prefix.""")
def _():
    from urllib.parse import unquote_plus
    event = {"Records": [
        {"eventName": "ObjectCreated:Put", "s3": {"bucket": {"name": "amerimed-inbox"},
                                                  "object": {"key": "inbox/claims/Claims+March+2024.csv", "size": 20480}}},
        {"eventName": "ObjectCreated:Put", "s3": {"bucket": {"name": "amerimed-inbox"},
                                                  "object": {"key": "inbox/scans/ct%20101.dcm", "size": 5242880}}}]}
    routes = {"inbox/claims/": "claims-loader", "inbox/scans/": "imaging-indexer"}
    for rec in event["Records"]:
        key = unquote_plus(rec["s3"]["object"]["key"])
        target = next((t for p, t in routes.items() if key.startswith(p)), "unhandled")
        print(rec["s3"]["bucket"]["name"], key, rec["s3"]["object"]["size"], "->", target)

@T.q(A, "Versioned buckets (stubbed)", """
On a versioned bucket, list versions of a claims file (`list_object_versions`, stubbed) and restore the previous version by copying it with `VersionId`.""")
def _():
    from datetime import datetime, timezone
    from botocore.stub import Stubber
    s3 = offline_client()
    versions = {"Versions": [
        {"Key": "claims.csv", "VersionId": "v3", "IsLatest": True, "LastModified": datetime(2024, 3, 3, tzinfo=timezone.utc)},
        {"Key": "claims.csv", "VersionId": "v2", "IsLatest": False, "LastModified": datetime(2024, 3, 2, tzinfo=timezone.utc)}]}
    with Stubber(s3) as stub:
        stub.add_response("list_object_versions", versions, {"Bucket": "amerimed-reports", "Prefix": "claims.csv"})
        stub.add_response("copy_object", {"CopyObjectResult": {"ETag": '"r"'}},
                          {"Bucket": "amerimed-reports", "Key": "claims.csv",
                           "CopySource": {"Bucket": "amerimed-reports", "Key": "claims.csv", "VersionId": "v2"}})
        vs = s3.list_object_versions(Bucket="amerimed-reports", Prefix="claims.csv")["Versions"]
        previous = next(v for v in vs if not v["IsLatest"])
        s3.copy_object(Bucket="amerimed-reports", Key="claims.csv",
                       CopySource={"Bucket": "amerimed-reports", "Key": "claims.csv", "VersionId": previous["VersionId"]})
    print("restored", previous["VersionId"], "as the latest version")

@T.q(A, "Cost-aware listing (offline)", """
Estimate request costs for a nightly job that lists 2 million keys (1,000 per LIST request) and downloads 5% of them, using example prices ($0.005 per 1,000
LIST, $0.0004 per 1,000 GET). Print requests and cost.""")
def _():
    import math
    keys = 2_000_000
    list_requests = math.ceil(keys / 1000)
    get_requests = int(keys * 0.05)
    cost = list_requests / 1000 * 0.005 + get_requests / 1000 * 0.0004
    print(list_requests, get_requests, f"${cost:.2f} per night")

@T.q(A, "Retry wrapper with backoff (offline)", """
Throttling (`SlowDown`, HTTP 503) can happen at high request rates. Write a decorator that retries on throttling ClientErrors with exponential backoff and
jitter (injectable sleep), and test it with a function that raises SlowDown twice.""")
def _():
    import functools
    import random
    from botocore.exceptions import ClientError

    def retry_throttling(attempts=4, base=0.1, sleep=lambda s: None, rng=random.Random(0)):
        def deco(fn):
            @functools.wraps(fn)
            def wrapper(*a, **k):
                for i in range(attempts):
                    try:
                        return fn(*a, **k)
                    except ClientError as e:
                        if e.response["Error"]["Code"] not in ("SlowDown", "Throttling", "RequestLimitExceeded") or i == attempts - 1:
                            raise
                        sleep(base * 2 ** i + rng.uniform(0, base))
            return wrapper
        return deco

    calls = []

    @retry_throttling()
    def upload():
        calls.append(1)
        if len(calls) < 3:
            raise ClientError({"Error": {"Code": "SlowDown", "Message": "Reduce your request rate"}}, "PutObject")
        return "uploaded"

    print(upload(), len(calls))

@T.q(A, "Local emulator", """
Point boto3 at a local S3-compatible emulator (LocalStack, MinIO or similar at `http://localhost:4566`) with `endpoint_url`, create a bucket, upload and list —
useful for integration tests without touching AWS.""", run=False)
def _():
    import boto3
    s3 = boto3.client("s3", endpoint_url="http://localhost:4566", region_name="us-east-1",
                      aws_access_key_id="test", aws_secret_access_key="test")
    s3.create_bucket(Bucket="amerimed-test")
    s3.put_object(Bucket="amerimed-test", Key="hello.txt", Body=b"hello from the emulator")
    print([o["Key"] for o in s3.list_objects_v2(Bucket="amerimed-test").get("Contents", [])])


# ---------------- Expert ----------------
@T.q(E, "Multipart transfers (part sizing and multipart ETags)", """
S3 multipart uploads need parts of at least 5 MiB (except the last) and at most 10,000 parts. Write
`plan_parts(size, preferred=8 * 1024**2)` returning the part size and count (grow the part size in whole MiB when the
preferred size would need more than 10,000 parts), and `multipart_etag(path, part_size)` that computes the ETag S3 gives
a multipart object: the MD5 of the concatenated binary MD5s of each part, hex, plus `-<parts>`. This lets you verify an
upload without downloading it. Single-part objects have a plain MD5 ETag.

Acceptance checks:

```python
import hashlib
from pathlib import Path
Path("small.txt").write_bytes(b"hello")
assert plan_parts(20 * 1024**2) == (8 * 1024**2, 3)
assert plan_parts(200 * 1024**3)[1] <= 10_000 and plan_parts(200 * 1024**3)[0] % 1024**2 == 0
assert plan_parts(1024) == (8 * 1024**2, 1)
Path("scan.bin").write_bytes(bytes(range(256)) * 50_000)          # 12.8 MB
etag = multipart_etag("scan.bin", 5 * 1024**2)
assert etag.endswith("-3") and len(etag) == 34
assert multipart_etag("small.txt", 5 * 1024**2) == hashlib.md5(b"hello").hexdigest()
```""")
def _():
    import hashlib
    from pathlib import Path

    MIB = 1024 ** 2

    def plan_parts(size, preferred=8 * MIB, max_parts=10_000, minimum=5 * MIB):
        part = max(preferred, minimum)
        while -(-size // part) > max_parts:
            part += MIB
        return part, max(1, -(-size // part))

    def multipart_etag(path, part_size):
        digests = []
        with open(path, "rb") as f:
            while chunk := f.read(part_size):
                digests.append(hashlib.md5(chunk).digest())
        if len(digests) <= 1:  # single part: the ETag is simply the MD5 of the content
            return digests[0].hex() if digests else hashlib.md5(b"").hexdigest()
        return f"{hashlib.md5(b''.join(digests)).hexdigest()}-{len(digests)}"

    Path("small.txt").write_bytes(b"hello")
    assert plan_parts(20 * MIB) == (8 * MIB, 3)
    print("200 GiB ->", plan_parts(200 * 1024 ** 3))
    assert plan_parts(200 * 1024 ** 3)[1] <= 10_000 and plan_parts(200 * 1024 ** 3)[0] % MIB == 0
    assert plan_parts(1024) == (8 * MIB, 1)
    Path("scan.bin").write_bytes(bytes(range(256)) * 50_000)
    etag = multipart_etag("scan.bin", 5 * MIB)
    print(etag)
    assert etag.endswith("-3") and len(etag) == 34
    assert multipart_etag("small.txt", 5 * MIB) == hashlib.md5(b"hello").hexdigest()


@T.q(E, "Listing with pagination (folder sizes from a stubbed client)", """
Write `folder_sizes(client, bucket, prefix, depth=2)` that uses the `list_objects_v2` **paginator** to walk every
object under a prefix and returns total bytes and object count per "folder" at the given depth (e.g.
`reports/2024/`), sorted by size descending. Test it offline with `botocore.stub.Stubber` and **three** pages joined by
`NextContinuationToken`, asserting the stubbed request parameters (including `ContinuationToken`).

Acceptance checks:

```python
r = stubbed_folder_sizes()
assert r == [("reports/2024/", 7000, 3), ("reports/2023/", 2500, 2), ("reports/", 10, 1)]
```""")
def _():
    from collections import defaultdict
    from botocore.stub import Stubber

    def folder_sizes(client, bucket, prefix, depth=2):
        totals = defaultdict(lambda: [0, 0])
        for page in client.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix):
            for obj in page.get("Contents", []):
                parts = obj["Key"].split("/")[:-1]
                folder = "/".join(parts[:depth]) + "/"
                totals[folder][0] += obj["Size"]
                totals[folder][1] += 1
        return sorted(((k, v[0], v[1]) for k, v in totals.items()), key=lambda t: -t[1])

    def stubbed_folder_sizes():
        client = offline_client()
        pages = [
            ([("reports/2024/01/claims.csv", 3000), ("reports/2024/02/claims.csv", 2000)], "t1"),
            ([("reports/2024/03/claims.csv", 2000), ("reports/2023/12/claims.csv", 1500)], "t2"),
            ([("reports/2023/11/claims.csv", 1000), ("reports/readme.txt", 10)], None),
        ]
        with Stubber(client) as stub:
            token = None
            for objects, next_token in pages:
                response = {"Contents": [{"Key": k, "Size": s} for k, s in objects], "KeyCount": len(objects),
                            "IsTruncated": next_token is not None}
                if next_token:
                    response["NextContinuationToken"] = next_token
                expected = {"Bucket": "amerimed-exports", "Prefix": "reports/"}
                if token:
                    expected["ContinuationToken"] = token
                stub.add_response("list_objects_v2", response, expected)
                token = next_token
            result = folder_sizes(client, "amerimed-exports", "reports/")
            stub.assert_no_pending_responses()
        return result

    r = stubbed_folder_sizes()
    print(r)
    assert r == [("reports/2024/", 7000, 3), ("reports/2023/", 2500, 2), ("reports/", 10, 1)]


@T.q(E, "Presigned URLs (inspecting and limiting them)", """
Generate presigned GET and PUT URLs offline (SigV4, dummy credentials) and write `inspect_url(url)` that parses the
query string and returns the bucket, key, method hint, expiry seconds and the signed headers. Enforce a policy in
`safe_presign(client, method, bucket, key, expires)`: at most 1 hour for GET and 15 minutes for PUT, keys must be under
`patients/<id>/` (no `..`), and PUTs must sign the `Content-Type` so the uploader cannot change it.

Acceptance checks:

```python
c = offline_client()
url = safe_presign(c, "get", "amerimed-docs", "patients/101/discharge.pdf", 600)
info = inspect_url(url)
assert info["bucket"] == "amerimed-docs" and info["key"] == "patients/101/discharge.pdf" and info["expires"] == 600
assert info["algorithm"] == "AWS4-HMAC-SHA256" and "host" in info["signed_headers"]
put = inspect_url(safe_presign(c, "put", "amerimed-docs", "patients/101/scan.png", 300, content_type="image/png"))
assert "content-type" in put["signed_headers"]
for args in (("get", "amerimed-docs", "patients/101/x.pdf", 7200), ("get", "amerimed-docs", "patients/../hr/salaries.csv", 60),
             ("put", "amerimed-docs", "patients/101/x.png", 3600)):
    try:
        safe_presign(c, *args); raise AssertionError(args)
    except ValueError:
        pass
```""")
def _():
    import re
    from urllib.parse import parse_qs, urlparse

    LIMITS = {"get": 3600, "put": 900}

    def safe_presign(client, method, bucket, key, expires, content_type=None):
        if expires > LIMITS[method]:
            raise ValueError(f"{method} URLs may live at most {LIMITS[method]} s")
        if ".." in key or not re.fullmatch(r"patients/\d+/[\w.-]+", key):
            raise ValueError(f"key {key!r} is not under patients/<id>/")
        params = {"Bucket": bucket, "Key": key}
        if method == "put":
            params["ContentType"] = content_type or "application/octet-stream"
        return client.generate_presigned_url(f"{method}_object", Params=params, ExpiresIn=expires)

    def inspect_url(url):
        u = urlparse(url)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        host_bucket = u.netloc.split(".s3")[0] if ".s3" in u.netloc else None
        path = u.path.lstrip("/")
        bucket, key = (host_bucket, path) if host_bucket else tuple(path.split("/", 1))
        return {"bucket": bucket, "key": key, "expires": int(q["X-Amz-Expires"]), "algorithm": q["X-Amz-Algorithm"],
                "signed_headers": q["X-Amz-SignedHeaders"].split(";"), "has_signature": len(q["X-Amz-Signature"]) == 64}

    c = offline_client()
    url = safe_presign(c, "get", "amerimed-docs", "patients/101/discharge.pdf", 600)
    info = inspect_url(url)
    print(info)
    assert info["bucket"] == "amerimed-docs" and info["key"] == "patients/101/discharge.pdf" and info["expires"] == 600
    assert info["algorithm"] == "AWS4-HMAC-SHA256" and "host" in info["signed_headers"]
    put = inspect_url(safe_presign(c, "put", "amerimed-docs", "patients/101/scan.png", 300, content_type="image/png"))
    print(put["signed_headers"])
    assert "content-type" in put["signed_headers"]
    for args in (("get", "amerimed-docs", "patients/101/x.pdf", 7200),
                 ("get", "amerimed-docs", "patients/../hr/salaries.csv", 60),
                 ("put", "amerimed-docs", "patients/101/x.png", 3600)):
        try:
            safe_presign(c, *args)
            raise AssertionError(args)
        except ValueError as e:
            print("ValueError:", e)


@T.q(E, "Uploading and downloading (planning a folder sync)", """
Write `plan_sync(local_dir, remote_objects, prefix, delete=False)` that compares a local folder with an S3 listing
(`[{"Key", "Size", "ETag"}]`) the way `aws s3 sync` does, but more precisely: upload when the key is missing remotely or
the size differs or the MD5 differs (compare with the ETag only for single-part ETags; for multipart ETags (`-N`)
fall back to size), skip identical files, and when `delete=True` list remote keys with no local file. Keys use `/` even
on Windows. `md5(text)` is a small helper returning the hex MD5 of a string. Return `{"upload": [...], "skip": [...], "delete": [...]}` sorted.

Acceptance checks:

```python
make_local()     # exports/a.csv "aaa", exports/b.csv "bbb", exports/sub/c.csv "ccc", exports/big.bin 10 bytes
remote = [{"Key": "exports/a.csv", "Size": 3, "ETag": '"' + md5("aaa") + '"'},
          {"Key": "exports/b.csv", "Size": 3, "ETag": '"' + md5("xxx") + '"'},
          {"Key": "exports/big.bin", "Size": 10, "ETag": '"0123456789abcdef0123456789abcdef-2"'},
          {"Key": "exports/old.csv", "Size": 5, "ETag": '"x"'}]
p = plan_sync("exports", remote, "exports/", delete=True)
assert p == {"upload": ["exports/b.csv", "exports/sub/c.csv"], "skip": ["exports/a.csv", "exports/big.bin"], "delete": ["exports/old.csv"]}
assert plan_sync("exports", remote, "exports/")["delete"] == []
```""")
def _():
    import hashlib
    from pathlib import Path

    def md5(text):
        return hashlib.md5(text.encode()).hexdigest()

    def make_local():
        for name, data in {"a.csv": b"aaa", "b.csv": b"bbb", "sub/c.csv": b"ccc", "big.bin": b"0123456789"}.items():
            p = Path("exports", name)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)

    def plan_sync(local_dir, remote_objects, prefix, delete=False):
        remote = {o["Key"]: o for o in remote_objects}
        local = {prefix + p.relative_to(local_dir).as_posix(): p for p in Path(local_dir).rglob("*") if p.is_file()}
        upload, skip = [], []
        for key, path in local.items():
            obj = remote.get(key)
            if obj is None or obj["Size"] != path.stat().st_size:
                upload.append(key)
                continue
            etag = obj["ETag"].strip('"')
            if "-" in etag:  # multipart: the ETag is not the file's MD5, so size is all we can compare cheaply
                skip.append(key)
            elif etag == hashlib.md5(path.read_bytes()).hexdigest():
                skip.append(key)
            else:
                upload.append(key)
        gone = sorted(set(remote) - set(local)) if delete else []
        return {"upload": sorted(upload), "skip": sorted(skip), "delete": gone}

    make_local()
    remote = [{"Key": "exports/a.csv", "Size": 3, "ETag": '"' + md5("aaa") + '"'},
              {"Key": "exports/b.csv", "Size": 3, "ETag": '"' + md5("xxx") + '"'},
              {"Key": "exports/big.bin", "Size": 10, "ETag": '"0123456789abcdef0123456789abcdef-2"'},
              {"Key": "exports/old.csv", "Size": 5, "ETag": '"x"'}]
    p = plan_sync("exports", remote, "exports/", delete=True)
    print(p)
    assert p == {"upload": ["exports/b.csv", "exports/sub/c.csv"], "skip": ["exports/a.csv", "exports/big.bin"],
                 "delete": ["exports/old.csv"]}
    assert plan_sync("exports", remote, "exports/")["delete"] == []


@T.q(E, "Error handling (mapping ClientError codes, exists checks and retries)", """
Wrap S3 errors in a small API: `exists(client, bucket, key)` uses `head_object` and returns False on 404 (note that
`head_object` errors carry the HTTP status code `"404"`, not `"NoSuchKey"`), re-raising anything else;
`read_text(client, bucket, key)` maps `NoSuchKey` to `FileNotFoundError` and `AccessDenied` to `PermissionError` with
a clear message; and the client is created with `Config(retries={"max_attempts": 5, "mode": "standard"})`. Test every
path with `Stubber.add_client_error` and `add_response`.

Acceptance checks:

```python
r = stubbed_error_paths()
assert r == {"exists_yes": True, "exists_no": False, "read": "patient_id,name", "missing": "FileNotFoundError",
             "denied": "PermissionError", "other": "ClientError", "retry_mode": "standard"}
```""")
def _():
    import boto3
    from botocore.config import Config
    from botocore.exceptions import ClientError
    from botocore.stub import Stubber

    def make_client():
        return boto3.client("s3", region_name="us-east-1", aws_access_key_id="testing",
                            aws_secret_access_key="testing",
                            config=Config(signature_version="s3v4", retries={"max_attempts": 5, "mode": "standard"}))

    def exists(client, bucket, key):
        try:
            client.head_object(Bucket=bucket, Key=key)
            return True
        except ClientError as e:
            if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
                return False
            raise

    def read_text(client, bucket, key):
        try:
            return client.get_object(Bucket=bucket, Key=key)["Body"].read().decode()
        except ClientError as e:
            code = e.response["Error"]["Code"]
            if code == "NoSuchKey":
                raise FileNotFoundError(f"s3://{bucket}/{key} does not exist") from e
            if code == "AccessDenied":
                raise PermissionError(f"no permission to read s3://{bucket}/{key}") from e
            raise

    def stubbed_error_paths():
        client, out = make_client(), {}
        b = "amerimed-exports"
        with Stubber(client) as stub:
            stub.add_response("head_object", {"ContentLength": 15}, {"Bucket": b, "Key": "a.csv"})
            stub.add_client_error("head_object", "404", "Not Found", 404, expected_params={"Bucket": b, "Key": "x.csv"})
            stub.add_response("get_object", {"Body": streaming_body(b"patient_id,name")}, {"Bucket": b, "Key": "a.csv"})
            stub.add_client_error("get_object", "NoSuchKey", "missing", 404)
            stub.add_client_error("get_object", "AccessDenied", "denied", 403)
            stub.add_client_error("get_object", "SlowDown", "please reduce your request rate", 503)
            out["exists_yes"] = exists(client, b, "a.csv")
            out["exists_no"] = exists(client, b, "x.csv")
            out["read"] = read_text(client, b, "a.csv")
            for label in ("missing", "denied", "other"):
                try:
                    read_text(client, b, "secret.csv")
                except Exception as e:
                    out[label] = type(e).__name__
                    print(label, "->", type(e).__name__, e)
            stub.assert_no_pending_responses()
        out["retry_mode"] = client.meta.config.retries["mode"]
        return out

    r = stubbed_error_paths()
    print(r)
    assert r == {"exists_yes": True, "exists_no": False, "read": "patient_id,name", "missing": "FileNotFoundError",
                 "denied": "PermissionError", "other": "ClientError", "retry_mode": "standard"}
