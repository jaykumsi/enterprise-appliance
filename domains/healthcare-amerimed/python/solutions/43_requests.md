# 43 · requests (HTTP Clients) — instructor solutions

[Instructor index](README.md) · [Student questions](../questions/43_requests.md) · Source: [43_requests.py](43_requests.py)

Reference answers only: any answer that produces the same result is acceptable. Output shown is from an actual run against `amerimed.py`.

## Helpers used in these answers

Some answers call these small helpers (sample files, setup). Define them first when running an answer on its own.

```python
def start_api():
    """Start a small local REST API in a background thread; returns (base_url, server). Call server.shutdown() when done."""
    import copy
    import json
    import threading
    import time
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, urlparse
    from amerimed import CLAIMS, PATIENTS
    db = {"patients": {p["patient_id"]: copy.deepcopy(p) for p in PATIENTS}, "flaky": 0}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, status, body=None, headers=None):
            data = json.dumps(body).encode() if body is not None else b""
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def body(self):
            n = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(n) or b"null")

        def authorized(self):
            return self.headers.get("Authorization") == "Bearer amerimed-token"

        def do_GET(self):
            url = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            parts = url.path.strip("/").split("/")
            if parts == ["patients"]:
                rows = [p for p in db["patients"].values() if all(str(p.get(k)) == v for k, v in q.items()
                                                                   if k not in ("page", "per_page"))]
                page, per = int(q.get("page", 1)), int(q.get("per_page", 100))
                chunk = rows[(page - 1) * per: page * per]
                nxt = f"/patients?page={page + 1}&per_page={per}" if page * per < len(rows) else None
                return self.send(200, {"data": chunk, "page": page, "next": nxt, "total": len(rows)})
            if len(parts) == 2 and parts[0] == "patients":
                p = db["patients"].get(int(parts[1])) if parts[1].isdigit() else None
                return self.send(200, p) if p else self.send(404, {"error": "patient not found"})
            if parts == ["claims"]:
                if not self.authorized():
                    return self.send(401, {"error": "missing or invalid token"}, {"WWW-Authenticate": "Bearer"})
                return self.send(200, [c for c in CLAIMS if q.get("status") in (None, c["status"])])
            if parts == ["slow"]:
                time.sleep(float(q.get("seconds", 1)))
                return self.send(200, {"ok": True})
            if parts == ["flaky"]:
                db["flaky"] += 1
                if db["flaky"] % 3:
                    return self.send(503, {"error": "try again"}, {"Retry-After": "0"})
                return self.send(200, {"ok": True, "attempt": db["flaky"]})
            if parts == ["echo"]:
                return self.send(200, {"headers": dict(self.headers), "query": q})
            self.send(404, {"error": "not found"})

        def do_POST(self):
            if self.path.rstrip("/") != "/patients":
                return self.send(404, {"error": "not found"})
            data = self.body()
            if not isinstance(data, dict) or not data.get("name"):
                return self.send(422, {"error": "name is required"})
            pid = max(db["patients"]) + 1
            db["patients"][pid] = {"patient_id": pid, **data}
            self.send(201, db["patients"][pid], {"Location": f"/patients/{pid}"})

        def do_PUT(self):
            pid = int(self.path.rstrip("/").split("/")[-1])
            if pid not in db["patients"]:
                return self.send(404, {"error": "patient not found"})
            db["patients"][pid] = {"patient_id": pid, **self.body()}
            self.send(200, db["patients"][pid])

        def do_PATCH(self):
            pid = int(self.path.rstrip("/").split("/")[-1])
            if pid not in db["patients"]:
                return self.send(404, {"error": "patient not found"})
            db["patients"][pid].update(self.body())
            self.send(200, db["patients"][pid])

        def do_DELETE(self):
            pid = int(self.path.rstrip("/").split("/")[-1])
            if db["patients"].pop(pid, None) is None:
                return self.send(404, {"error": "patient not found"})
            self.send(204)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}", server
```

## Beginner

### HTTP-B01 · GET

GET `/patients/101` with `requests.get`, print the status code and the patient's name from `response.json()`.

```python
import requests
base, server = start_api()
r = requests.get(f"{base}/patients/101", timeout=5)
print(r.status_code, r.json()["name"])
server.shutdown()
```

Output:

```text
200 Maria Lopez
```

### HTTP-B02 · Status codes

GET a patient that doesn't exist (`/patients/999`). Print the status code, `r.ok`, and the error message from the JSON body.

```python
import requests
base, server = start_api()
r = requests.get(f"{base}/patients/999", timeout=5)
print(r.status_code, r.ok, r.json()["error"])
server.shutdown()
```

Output:

```text
404 False patient not found
```

### HTTP-B03 · GET with params

GET `/patients` with query parameters `params={"state": "TX"}` and print the names. Also print the final URL (`r.url`).

```python
import requests
base, server = start_api()
r = requests.get(f"{base}/patients", params={"state": "TX"}, timeout=5)
print([p["name"] for p in r.json()["data"]], r.url.split("?")[1])
server.shutdown()
```

Output:

```text
['Maria Lopez', 'Emily Davis'] state=TX
```

### HTTP-B04 · Response headers

Print the `Content-Type` header of a response and the response's encoding.

```python
import requests
base, server = start_api()
r = requests.get(f"{base}/patients/102", timeout=5)
print(r.headers["Content-Type"], r.headers.get("content-type"), r.encoding)
server.shutdown()
```

Output:

```text
application/json application/json utf-8
```

### HTTP-B05 · POST

POST a new patient `{"name": "Liam Patel", "state": "TX", "insurance": "Cigna"}` with `json=`. Print the status code, the new id and the `Location`
header.

```python
import requests
base, server = start_api()
r = requests.post(f"{base}/patients", json={"name": "Liam Patel", "state": "TX", "insurance": "Cigna"}, timeout=5)
print(r.status_code, r.json()["patient_id"], r.headers["Location"])
server.shutdown()
```

Output:

```text
201 109 /patients/109
```

### HTTP-B06 · PUT

Replace patient 104 with PUT (send a full record) and print the returned email.

```python
import requests
base, server = start_api()
r = requests.put(f"{base}/patients/104", json={"name": "Robert Chen", "state": "CA", "insurance": "Medicaid",
                                               "email": "rchen@example.com"}, timeout=5)
print(r.status_code, r.json()["email"])
server.shutdown()
```

Output:

```text
200 rchen@example.com
```

### HTTP-B07 · DELETE

DELETE patient 108, then GET it to confirm it's gone (404).

```python
import requests
base, server = start_api()
print(requests.delete(f"{base}/patients/108", timeout=5).status_code, requests.get(f"{base}/patients/108", timeout=5).status_code)
server.shutdown()
```

Output:

```text
204 404
```

### HTTP-B08 · raise_for_status

Use `r.raise_for_status()` to turn 4xx/5xx responses into exceptions; catch `requests.HTTPError` for `/patients/999`.

```python
import requests
base, server = start_api()
try:
    requests.get(f"{base}/patients/999", timeout=5).raise_for_status()
except requests.HTTPError as e:
    print("HTTPError:", e.response.status_code)
server.shutdown()
```

Output:

```text
HTTPError: 404
```

### HTTP-B09 · Timeouts

Call `/slow?seconds=2` with `timeout=0.5` and catch `requests.Timeout`. Explain in a comment why every request needs a timeout.

```python
import requests
base, server = start_api()
try:
    requests.get(f"{base}/slow", params={"seconds": 2}, timeout=0.5)
except requests.Timeout:
    print("timed out")  # without a timeout a hung server would block your program forever
server.shutdown()
```

Output:

```text
timed out
```

### HTTP-B10 · Connection errors

Request a port where nothing is listening (`http://127.0.0.1:9`) and catch `requests.ConnectionError`.

```python
import requests
try:
    requests.get("http://127.0.0.1:9/patients", timeout=2)
except requests.ConnectionError:
    print("could not connect")
```

Output:

```text
----------------------------------------
Exception occurred during processing of request from ('127.0.0.1', 60885)
Traceback (most recent call last):
  File "C:\Python314\Lib\socketserver.py", line 697, in process_request_thread
    self.finish_request(request, client_address)
    ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 362, in finish_request
    self.RequestHandlerClass(request, client_address, self)
    ~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 766, in __init__
    self.handle()
    ~~~~~~~~~~~^^
  File "C:\Python314\Lib\http\server.py", line 500, in handle
    self.handle_one_request()
    ~~~~~~~~~~~~~~~~~~~~~~~^^
  File "C:\Python314\Lib\http\server.py", line 488, in handle_one_request
    method()
    ~~~~~~^^
  File "C:\Code\python-assignments\solutions\43_requests.py", line 64, in do_GET
    return self.send(200, {"ok": True})
           ~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  File "C:\Code\python-assignments\solutions\43_requests.py", line 35, in send
    self.wfile.write(data)
    ~~~~~~~~~~~~~~~~^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 845, in write
    self._sock.sendall(b)
    ~~~~~~~~~~~~~~~~~~^^^
ConnectionAbortedError: [WinError 10053] An established connection was aborted by the software in your host machine
----------------------------------------
could not connect
```

### HTTP-B11 · Request headers

Send custom headers (`Accept: application/json`, `X-Request-ID: r-101`) to `/echo` and print what the server received.

```python
import requests
base, server = start_api()
r = requests.get(f"{base}/echo", headers={"Accept": "application/json", "X-Request-ID": "r-101"}, timeout=5)
print(r.json()["headers"]["X-Request-ID"], r.json()["headers"]["Accept"])
server.shutdown()
```

Output:

```text
r-101 application/json
```

### HTTP-B12 · Response text vs json

Print `r.text` (raw string) and `r.json()` (parsed) for `/patients/103` and their types.

```python
import requests
base, server = start_api()
r = requests.get(f"{base}/patients/103", timeout=5)
print(type(r.text).__name__, r.text[:30], type(r.json()).__name__)
server.shutdown()
```

Output:

```text
str {"patient_id": 103, "name": "A dict
```

### HTTP-B13 · Validation errors

POST a patient without a name and print the 422 status and the error message.

```python
import requests
base, server = start_api()
r = requests.post(f"{base}/patients", json={"state": "TX"}, timeout=5)
print(r.status_code, r.json()["error"])
server.shutdown()
```

Output:

```text
422 name is required
```

### HTTP-B14 · Authentication

GET `/claims` without a token (401), then with header `Authorization: Bearer amerimed-token` (200). Print status codes and the number of claims.

```python
import requests
base, server = start_api()
print(requests.get(f"{base}/claims", timeout=5).status_code)
r = requests.get(f"{base}/claims", headers={"Authorization": "Bearer amerimed-token"}, timeout=5)
print(r.status_code, len(r.json()))
server.shutdown()
```

Output:

```text
401
200 8
```

### HTTP-B15 · Elapsed time

Print how long a request took using `r.elapsed` (show only whether it was under 1 second so the output is stable).

```python
import requests
base, server = start_api()
r = requests.get(f"{base}/patients/101", timeout=5)
print(type(r.elapsed).__name__, r.elapsed.total_seconds() < 1)
server.shutdown()
```

Output:

```text
timedelta True
```

## Intermediate

### HTTP-I01 · Sessions

Use a `requests.Session` to reuse connections and default headers (auth token, User-Agent) across several calls. Fetch Denied and Paid claims.

```python
import requests
base, server = start_api()
with requests.Session() as s:
    s.headers.update({"Authorization": "Bearer amerimed-token", "User-Agent": "amerimed-client/1.0"})
    for status in ("Denied", "Paid"):
        r = s.get(f"{base}/claims", params={"status": status}, timeout=5)
        print(status, [c["claim_id"] for c in r.json()])
server.shutdown()
```

Output:

```text
Denied ['C-5003', 'C-5008']
Paid ['C-5001', 'C-5002', 'C-5004', 'C-5006', 'C-5007']
```

### HTTP-I02 · Pagination

Fetch all patients page by page from `/patients?per_page=3`, following the `next` link until it is null. Print the pages visited and total count.

```python
import requests
base, server = start_api()
url, pages, patients = f"{base}/patients?per_page=3", 0, []
while url:
    body = requests.get(url, timeout=5).json()
    pages += 1
    patients += body["data"]
    url = f"{base}{body['next']}" if body["next"] else None
print(pages, len(patients))
server.shutdown()
```

Output:

```text
3 8
```

### HTTP-I03 · PATCH

Update only the phone number of patient 106 with PATCH and show the other fields are unchanged.

```python
import requests
base, server = start_api()
before = requests.get(f"{base}/patients/106", timeout=5).json()
after = requests.patch(f"{base}/patients/106", json={"phone": "305-555-0106"}, timeout=5).json()
print(after["phone"], {k for k in before if before[k] != after[k]})
server.shutdown()
```

Output:

```text
305-555-0106 {'phone'}
```

### HTTP-I04 · Retries

`/flaky` fails with 503 twice then succeeds. Write a retry loop (max 5 attempts, exponential backoff with tiny sleeps) that only retries 5xx
responses and connection errors.

```python
import time
import requests
base, server = start_api()

def get_with_retry(url, attempts=5, backoff=0.01):
    for i in range(1, attempts + 1):
        try:
            r = requests.get(url, timeout=5)
            if r.status_code < 500:
                return r, i
        except requests.ConnectionError:
            pass
        time.sleep(backoff * 2 ** (i - 1))
    raise RuntimeError(f"gave up after {attempts} attempts")

r, attempts = get_with_retry(f"{base}/flaky")
print(r.status_code, "after", attempts, "attempts")
server.shutdown()
```

Output:

```text
200 after 3 attempts
```

### HTTP-I05 · Retry with urllib3

Configure automatic retries on a Session with `HTTPAdapter(max_retries=Retry(total=5, status_forcelist=[503], backoff_factor=0))` and call `/flaky`.

```python
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
base, server = start_api()
s = requests.Session()
s.mount("http://", HTTPAdapter(max_retries=Retry(total=5, status_forcelist=[503], backoff_factor=0,
                                                 allowed_methods=["GET"], respect_retry_after_header=False)))
r = s.get(f"{base}/flaky", timeout=5)
print(r.status_code, r.json())
s.close()
server.shutdown()
```

Output:

```text
200 {'ok': True, 'attempt': 3}
```

### HTTP-I06 · Error handling wrapper

Write `api_get(path)` that returns parsed JSON or raises a custom `ApiError(status, message)` built from the error body, and handles timeouts and
connection errors with clear messages. Test 3 cases.

```python
import requests
base, server = start_api()

class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(f"{status}: {message}")
        self.status = status

def api_get(path, timeout=5):
    try:
        r = requests.get(f"{base}{path}", timeout=timeout)
    except requests.Timeout:
        raise ApiError(0, "timed out") from None
    except requests.ConnectionError:
        raise ApiError(0, "cannot reach the AmeriMed API") from None
    if not r.ok:
        raise ApiError(r.status_code, r.json().get("error", r.reason))
    return r.json()

for path, timeout in (("/patients/101", 5), ("/patients/999", 5), ("/slow?seconds=1", 0.2)):
    try:
        print(api_get(path, timeout)["name"])
    except ApiError as e:
        print("ApiError", e)
server.shutdown()
```

Output:

```text
Maria Lopez
ApiError 404: patient not found
ApiError 0: timed out
```

### HTTP-I07 · Creating many records

Create 3 new patients by POSTing in a loop and collect their new ids; then GET `/patients` and check the total grew by 3.

```python
import requests
base, server = start_api()
before = requests.get(f"{base}/patients", timeout=5).json()["total"]
ids = [requests.post(f"{base}/patients", json={"name": n, "state": "TX"}, timeout=5).json()["patient_id"]
       for n in ("Ana Ruiz", "Ben Ode", "Cara Diaz")]
print(ids, requests.get(f"{base}/patients", timeout=5).json()["total"] - before)
server.shutdown()
```

Output:

```text
[109, 110, 111] 3
----------------------------------------
Exception occurred during processing of request from ('127.0.0.1', 49830)
Traceback (most recent call last):
  File "C:\Python314\Lib\socketserver.py", line 697, in process_request_thread
    self.finish_request(request, client_address)
    ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 362, in finish_request
    self.RequestHandlerClass(request, client_address, self)
    ~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 766, in __init__
    self.handle()
    ~~~~~~~~~~~^^
  File "C:\Python314\Lib\http\server.py", line 500, in handle
    self.handle_one_request()
    ~~~~~~~~~~~~~~~~~~~~~~~^^
  File "C:\Python314\Lib\http\server.py", line 488, in handle_one_request
    method()
    ~~~~~~^^
  File "C:\Code\python-assignments\solutions\43_requests.py", line 64, in do_GET
    return self.send(200, {"ok": True})
           ~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  File "C:\Code\python-assignments\solutions\43_requests.py", line 35, in send
    self.wfile.write(data)
    ~~~~~~~~~~~~~~~~^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 845, in write
    self._sock.sendall(b)
    ~~~~~~~~~~~~~~~~~~^^^
ConnectionAbortedError: [WinError 10053] An established connection was aborted by the software in your host machine
----------------------------------------
```

### HTTP-I08 · Form data vs JSON

Show the difference between `data=` (form-encoded) and `json=`: send both to an endpoint that echoes headers and print the Content-Type each
produced. (Use `requests.Request(...).prepare()` to inspect without sending.)

```python
import requests
a = requests.Request("POST", "http://example.invalid/x", data={"name": "Maria"}).prepare()
b = requests.Request("POST", "http://example.invalid/x", json={"name": "Maria"}).prepare()
print(a.headers["Content-Type"], a.body, "|", b.headers["Content-Type"], b.body)
```

Output:

```text
application/x-www-form-urlencoded name=Maria | application/json b'{"name": "Maria"}'
```

### HTTP-I09 · Preparing requests

Build and inspect a request without sending it: method, URL with encoded params (`name=Maria Lopez`), headers and body. Then send the prepared
request with a Session.

```python
import requests
base, server = start_api()
req = requests.Request("GET", f"{base}/echo", params={"name": "Maria Lopez", "state": "TX"}, headers={"X-Trace": "1"})
prepared = req.prepare()
print(prepared.method, prepared.url.split("?")[1], prepared.headers["X-Trace"])
with requests.Session() as s:
    print(s.send(prepared, timeout=5).json()["query"])
server.shutdown()
```

Output:

```text
GET name=Maria+Lopez&state=TX 1
{'name': 'Maria Lopez', 'state': 'TX'}
```

### HTTP-I10 · Downloading files

Download a large JSON response with `stream=True` and `iter_content(chunk_size=1024)`, writing to a file; print the file size. Close the response.

```python
import os
import requests
base, server = start_api()
with requests.get(f"{base}/patients", timeout=5, stream=True) as r:
    with open("patients.json", "wb") as f:
        for chunk in r.iter_content(chunk_size=1024):
            f.write(chunk)
print(os.path.getsize("patients.json") > 1000)
server.shutdown()
```

Output:

```text
True
```

### HTTP-I11 · Parallel requests

Fetch patients 101-108 concurrently with `ThreadPoolExecutor(max_workers=4)` and a shared Session, and print the names in id order.

```python
from concurrent.futures import ThreadPoolExecutor
import requests
base, server = start_api()
with requests.Session() as s, ThreadPoolExecutor(max_workers=4) as pool:
    names = list(pool.map(lambda pid: s.get(f"{base}/patients/{pid}", timeout=5).json()["name"], range(101, 109)))
print(names)
server.shutdown()
```

Output:

```text
['Maria Lopez', 'James Carter', 'Aisha Khan', 'Robert Chen', 'Emily Davis', 'David Wilson', 'Sofia Rossi', 'Michael Brown']
```

### HTTP-I12 · Auth classes

Write a custom `requests.auth.AuthBase` subclass `BearerAuth(token)` and use `auth=BearerAuth(...)` on a request to `/claims`.

```python
import requests
from requests.auth import AuthBase
base, server = start_api()

class BearerAuth(AuthBase):
    def __init__(self, token):
        self.token = token

    def __call__(self, r):
        r.headers["Authorization"] = f"Bearer {self.token}"
        return r

print(requests.get(f"{base}/claims", auth=BearerAuth("amerimed-token"), timeout=5).status_code,
      requests.get(f"{base}/claims", auth=BearerAuth("wrong"), timeout=5).status_code)
server.shutdown()
```

Output:

```text
200 401
```

### HTTP-I13 · Response hooks

Use a response hook (`hooks={"response": fn}`) on a Session to log method, URL path and status for every request.

```python
from urllib.parse import urlparse
import requests
base, server = start_api()
log = []
with requests.Session() as s:
    s.hooks["response"].append(lambda r, *a, **k: log.append((r.request.method, urlparse(r.url).path, r.status_code)))
    s.get(f"{base}/patients/101", timeout=5)
    s.get(f"{base}/patients/999", timeout=5)
    s.delete(f"{base}/patients/107", timeout=5)
print(log)
server.shutdown()
```

Output:

```text
[('GET', '/patients/101', 200), ('GET', '/patients/999', 404), ('DELETE', '/patients/107', 204)]
```

### HTTP-I14 · Base URL client

Write a small `AmeriMedClient(base_url, token)` class wrapping a Session with methods `get_patient`, `find_patients(**filters)`, `create_patient` and
`claims(status=None)`. Use it end to end.

```python
import requests
base, server = start_api()

class AmeriMedClient:
    def __init__(self, base_url, token=None, timeout=5):
        self.base, self.timeout = base_url.rstrip("/"), timeout
        self.s = requests.Session()
        if token:
            self.s.headers["Authorization"] = f"Bearer {token}"

    def _req(self, method, path, **kw):
        r = self.s.request(method, f"{self.base}{path}", timeout=self.timeout, **kw)
        r.raise_for_status()
        return r.json() if r.content else None

    def get_patient(self, pid):
        return self._req("GET", f"/patients/{pid}")

    def find_patients(self, **filters):
        return self._req("GET", "/patients", params=filters)["data"]

    def create_patient(self, **fields):
        return self._req("POST", "/patients", json=fields)

    def claims(self, status=None):
        return self._req("GET", "/claims", params={"status": status} if status else None)

c = AmeriMedClient(base, token="amerimed-token")
print(c.get_patient(103)["name"], [p["name"] for p in c.find_patients(insurance="Medicare")])
print(c.create_patient(name="Liam Patel")["patient_id"], len(c.claims("Paid")))
server.shutdown()
```

Output:

```text
Aisha Khan ['Maria Lopez', 'David Wilson']
109 5
```

### HTTP-I15 · Timeout tuple

Use separate connect and read timeouts `timeout=(1, 0.3)`: the connect succeeds but `/slow?seconds=1` exceeds the read timeout. Catch
`requests.ReadTimeout`.

```python
import requests
base, server = start_api()
try:
    requests.get(f"{base}/slow", params={"seconds": 1}, timeout=(1, 0.3))
except requests.ReadTimeout:
    print("read timeout (connected fine)")
server.shutdown()
```

Output:

```text
read timeout (connected fine)
```

## Advanced

### HTTP-A01 · Testing with a fake transport

Unit-test client code without any server by mounting a custom `requests.adapters.BaseAdapter` that returns canned `requests.Response` objects for
given URLs. Test `get_patient_name(session, pid)` for 200 and 404 cases.

```python
import json
import requests
from requests.adapters import BaseAdapter

class FakeAdapter(BaseAdapter):
    def __init__(self, routes):
        super().__init__()
        self.routes = routes

    def send(self, request, **kwargs):
        status, body = self.routes.get(request.url, (404, {"error": "not found"}))
        resp = requests.Response()
        resp.status_code, resp._content, resp.url, resp.request = status, json.dumps(body).encode(), request.url, request
        resp.headers["Content-Type"] = "application/json"
        return resp

    def close(self):
        pass

def get_patient_name(session, pid):
    r = session.get(f"https://api.amerimed.example/patients/{pid}", timeout=5)
    return r.json()["name"] if r.ok else None

s = requests.Session()
s.mount("https://api.amerimed.example", FakeAdapter({"https://api.amerimed.example/patients/101": (200, {"name": "Maria Lopez"})}))
assert get_patient_name(s, 101) == "Maria Lopez"
assert get_patient_name(s, 999) is None
print("client tests passed")
```

Output:

```text
client tests passed
```

### HTTP-A02 · Rate limiting the client

Implement a client-side rate limiter (token bucket: 5 requests per second, fake clock) wrapped around a Session's `request` method, and show the
calls that would have to wait.

```python
import requests
base, server = start_api()

class TokenBucket:
    def __init__(self, rate, clock):
        self.rate, self.tokens, self.clock, self.last = rate, rate, clock, clock()

    def acquire(self):
        now = self.clock()
        self.tokens = min(self.rate, self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens >= 1:
            self.tokens -= 1
            return 0.0
        wait = (1 - self.tokens) / self.rate
        self.tokens = 0
        return wait

times = iter([0, 0, 0.05, 0.1, 0.1, 0.12, 0.13, 0.5])
bucket = TokenBucket(5, lambda: next(times))
waits = []
with requests.Session() as s:
    for pid in range(101, 108):
        waits.append(round(bucket.acquire(), 3))
        s.get(f"{base}/patients/{pid}", timeout=5)
print(waits)
server.shutdown()
```

Output:

```text
[0.0, 0.0, 0.0, 0.0, 0.0, 0.07, 0.0]
----------------------------------------
Exception occurred during processing of request from ('127.0.0.1', 49864)
Traceback (most recent call last):
  File "C:\Python314\Lib\socketserver.py", line 697, in process_request_thread
    self.finish_request(request, client_address)
    ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 362, in finish_request
    self.RequestHandlerClass(request, client_address, self)
    ~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 766, in __init__
    self.handle()
    ~~~~~~~~~~~^^
  File "C:\Python314\Lib\http\server.py", line 500, in handle
    self.handle_one_request()
    ~~~~~~~~~~~~~~~~~~~~~~~^^
  File "C:\Python314\Lib\http\server.py", line 488, in handle_one_request
    method()
    ~~~~~~^^
  File "C:\Code\python-assignments\solutions\43_requests.py", line 64, in do_GET
    return self.send(200, {"ok": True})
           ~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  File "C:\Code\python-assignments\solutions\43_requests.py", line 35, in send
    self.wfile.write(data)
    ~~~~~~~~~~~~~~~~^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 845, in write
    self._sock.sendall(b)
    ~~~~~~~~~~~~~~~~~~^^^
ConnectionAbortedError: [WinError 10053] An established connection was aborted by the software in your host machine
----------------------------------------
```

### HTTP-A03 · Idempotency keys

POST is not idempotent: retrying after a timeout could create duplicates. Implement client-side idempotency: send an `Idempotency-Key` header and
show (with a fake server dict) that a retried POST with the same key returns the original result instead of creating a second patient.

```python
import uuid
created, by_key = [], {}

def fake_post(payload, key):
    if key in by_key:
        return 200, by_key[key]
    record = {"patient_id": 200 + len(created), **payload}
    created.append(record)
    by_key[key] = record
    return 201, record

key = str(uuid.uuid5(uuid.NAMESPACE_URL, "intake/2024-03-01/liam-patel"))
first = fake_post({"name": "Liam Patel"}, key)
retry = fake_post({"name": "Liam Patel"}, key)
print(first[0], retry[0], first[1] == retry[1], len(created))
```

Output:

```text
201 200 True 1
```

### HTTP-A04 · Circuit breaker

Wrap API calls in a circuit breaker: after 3 consecutive failures (5xx or connection errors) stop calling for a cooldown period (fake clock), then
allow one trial call (half-open). Drive it with `/flaky` and a dead port.

```python
import requests
base, server = start_api()

class CircuitBreaker:
    def __init__(self, threshold=3, cooldown=10, clock=None):
        self.threshold, self.cooldown, self.clock = threshold, cooldown, clock
        self.failures, self.opened_at = 0, None

    def call(self, fn):
        if self.opened_at is not None:
            if self.clock() - self.opened_at < self.cooldown:
                return "open: call skipped"
            self.opened_at = None  # half-open: allow one trial
        try:
            r = fn()
            if r.status_code >= 500:
                raise requests.HTTPError(r.status_code)
            self.failures = 0
            return f"ok {r.status_code}"
        except (requests.ConnectionError, requests.HTTPError) as e:
            self.failures += 1
            if self.failures >= self.threshold:
                self.opened_at = self.clock()
            return f"failed ({type(e).__name__})"

now = [0]
cb = CircuitBreaker(clock=lambda: now[0])
dead = lambda: requests.get("http://127.0.0.1:9/x", timeout=1)  # noqa: E731
results = [cb.call(dead) for _ in range(4)]
now[0] = 11
results.append(cb.call(lambda: requests.get(f"{base}/patients/101", timeout=5)))
print(results)
server.shutdown()
```

Output:

```text
['failed (ConnectTimeout)', 'failed (ConnectTimeout)', 'failed (ConnectTimeout)', 'open: call skipped', 'ok 200']
```

### HTTP-A05 · Bulk sync

Synchronise a local CSV of patient contact updates to the API: for each row PATCH only changed fields (compare with GET), collect results
(updated/unchanged/not found) and print a summary. Use a Session.

```python
import csv
import requests
base, server = start_api()
with open("updates.csv", "w", newline="") as f:
    csv.writer(f).writerows([["patient_id", "phone", "email"], [101, "512-555-0101", "maria.lopez@example.com"],
                             [104, "415-555-0104", "rchen@example.com"], [999, "000", "x@y.z"]])
summary = {"updated": [], "unchanged": [], "not found": []}
with requests.Session() as s, open("updates.csv", newline="") as f:
    for row in csv.DictReader(f):
        r = s.get(f"{base}/patients/{row['patient_id']}", timeout=5)
        if r.status_code == 404:
            summary["not found"].append(row["patient_id"])
            continue
        current = r.json()
        changes = {k: v for k, v in row.items() if k != "patient_id" and current.get(k) != v}
        if changes:
            s.patch(f"{base}/patients/{row['patient_id']}", json=changes, timeout=5).raise_for_status()
            summary["updated"].append((row["patient_id"], sorted(changes)))
        else:
            summary["unchanged"].append(row["patient_id"])
print(summary)
server.shutdown()
```

Output:

```text
{'updated': [('104', ['email'])], 'unchanged': ['101'], 'not found': ['999']}
```

### HTTP-A06 · Async alternative

The same fan-out with asyncio: since requests is blocking, use `asyncio.to_thread` + a Semaphore(3) to fetch patients 101-108 concurrently from
async code, preserving order.

```python
import asyncio
import requests
base, server = start_api()

async def main():
    sem = asyncio.Semaphore(3)
    session = requests.Session()

    async def fetch(pid):
        async with sem:
            r = await asyncio.to_thread(session.get, f"{base}/patients/{pid}", timeout=5)
            return r.json()["name"]

    try:
        return await asyncio.gather(*(fetch(p) for p in range(101, 109)))
    finally:
        session.close()

print(asyncio.run(main()))
server.shutdown()
```

Output:

```text
['Maria Lopez', 'James Carter', 'Aisha Khan', 'Robert Chen', 'Emily Davis', 'David Wilson', 'Sofia Rossi', 'Michael Brown']
```

### HTTP-A07 · Caching responses

Add a simple client-side cache with time-to-live to GET requests (dict keyed by URL+params, fake clock) and count how many real network calls were
made for repeated lookups.

```python
import requests
base, server = start_api()

class CachedClient:
    def __init__(self, ttl, clock):
        self.ttl, self.clock, self.cache, self.network_calls = ttl, clock, {}, 0
        self.s = requests.Session()

    def get(self, path, **params):
        key = (path, tuple(sorted(params.items())))
        hit = self.cache.get(key)
        if hit and self.clock() - hit[0] < self.ttl:
            return hit[1]
        self.network_calls += 1
        data = self.s.get(f"{base}{path}", params=params, timeout=5).json()
        self.cache[key] = (self.clock(), data)
        return data

now = [0]
c = CachedClient(ttl=60, clock=lambda: now[0])
for t in (0, 10, 30, 61, 62):
    now[0] = t
    c.get("/patients/101")
c.get("/patients", state="TX")
print("network calls:", c.network_calls)
c.s.close()
server.shutdown()
```

Output:

```text
network calls: 3
```

### HTTP-A08 · Respecting Retry-After

When the server answers 503 with a `Retry-After` header, wait that many seconds (capped) before retrying. Implement it for `/flaky` and record the
waits (the test server sends `Retry-After: 0`).

```python
import time
import requests
base, server = start_api()
waits = []
for attempt in range(1, 6):
    r = requests.get(f"{base}/flaky", timeout=5)
    if r.status_code != 503:
        break
    wait = min(float(r.headers.get("Retry-After", 1)), 5)
    waits.append(wait)
    time.sleep(wait)
print(r.status_code, "attempts:", attempt, "waits:", waits)
server.shutdown()
```

Output:

```text
200 attempts: 3 waits: [0.0, 0.0]
```

### HTTP-A09 · Security practices

Show secure defaults: never disable TLS verification in production (`verify=False` warns), keep tokens out of URLs/logs (redact `Authorization` when
logging a prepared request), and set timeouts. Write `redacted(prepared)` that returns a loggable dict.

```python
import requests
req = requests.Request("GET", "https://api.amerimed.example/claims", params={"status": "Denied"},
                       headers={"Authorization": "Bearer amerimed-token", "X-Request-ID": "r-1"}).prepare()

def redacted(prepared):
    headers = {k: ("***" if k.lower() in ("authorization", "cookie", "x-api-key") else v) for k, v in prepared.headers.items()}
    return {"method": prepared.method, "url": prepared.url, "headers": headers}

print(redacted(req))
```

Output:

```text
{'method': 'GET', 'url': 'https://api.amerimed.example/claims?status=Denied', 'headers': {'Authorization': '***', 'X-Request-ID': 'r-1'}}
```

### HTTP-A10 · Contract checks

Validate API responses against a JSON Schema in the client (fail fast if the server changes its contract). Validate `/patients/101` and a modified
response missing `name`.

```python
import jsonschema
import requests
base, server = start_api()
schema = {"type": "object", "required": ["patient_id", "name", "state"],
          "properties": {"patient_id": {"type": "integer"}, "name": {"type": "string"}}}
data = requests.get(f"{base}/patients/101", timeout=5).json()
jsonschema.validate(data, schema)
bad = {k: v for k, v in data.items() if k != "name"}
try:
    jsonschema.validate(bad, schema)
except jsonschema.ValidationError as e:
    print("contract broken:", e.message)
print("live response valid")
server.shutdown()
```

Output:

```text
contract broken: 'name' is a required property
live response valid
```

### HTTP-A11 · Streaming JSON lines

Consume a large JSON Lines download with `stream=True` and `iter_lines()`, processing one record at a time. (Serve a JSON Lines file with a local
`http.server` instance of your own built from 5,000 claim records.)

```python
import json
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import requests
with open("claims.jsonl", "w") as f:
    for i in range(5000):
        f.write(json.dumps({"claim_id": f"C-{i}", "status": "Denied" if i % 10 == 0 else "Paid"}) + "\n")

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

import os
srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=os.getcwd()))
threading.Thread(target=srv.serve_forever, daemon=True).start()
denied = 0
with requests.get(f"http://127.0.0.1:{srv.server_address[1]}/claims.jsonl", stream=True, timeout=5) as r:
    for line in r.iter_lines():
        if line and json.loads(line)["status"] == "Denied":
            denied += 1
print(denied)
srv.shutdown()
```

Output:

```text
500
```

### HTTP-A12 · Optimistic concurrency

Prevent lost updates with ETags: simulate a server that returns an `ETag` (version) and rejects a PUT with a stale `If-Match` (412). Two clients
read version 1; the first update succeeds, the second gets 412, re-reads and retries.

```python
import hashlib
import json
store = {"record": {"patient_id": 104, "email": None}}

def etag(rec):
    return hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()[:10]

def get():
    return 200, dict(store["record"]), etag(store["record"])

def put(new, if_match):
    if if_match != etag(store["record"]):
        return 412, None
    store["record"] = new
    return 200, new

_, a, tag_a = get()
_, b, tag_b = get()
print(put({**a, "email": "rchen@example.com"}, tag_a)[0])
status, _ = put({**b, "phone": "415-555-0000"}, tag_b)
print(status)
_, fresh, tag = get()
print(put({**fresh, "phone": "415-555-0000"}, tag)[0], store["record"])
```

Output:

```text
200
412
200 {'patient_id': 104, 'email': 'rchen@example.com', 'phone': '415-555-0000'}
```

### HTTP-A13 · Structured logging of calls

Instrument a Session so every call logs a JSON line with method, path, status, duration (ms, rounded to a bucket so output is stable) and request id
(generated per call and sent as `X-Request-ID`).

```python
import itertools
import json
import time
from urllib.parse import urlparse
import requests
base, server = start_api()
ids = (f"req-{i:03d}" for i in itertools.count(1))
lines = []

class InstrumentedSession(requests.Session):
    def request(self, method, url, **kw):
        rid = next(ids)
        kw.setdefault("headers", {})["X-Request-ID"] = rid
        start = time.perf_counter()
        r = super().request(method, url, **kw)
        ms = (time.perf_counter() - start) * 1000
        lines.append(json.dumps({"rid": rid, "method": method, "path": urlparse(url).path, "status": r.status_code,
                                 "ms": "<100" if ms < 100 else ">=100"}))
        return r

with InstrumentedSession() as s:
    s.get(f"{base}/patients/101", timeout=5)
    s.post(f"{base}/patients", json={"name": "Zoe Hart"}, timeout=5)
    s.get(f"{base}/patients/999", timeout=5)
print("\n".join(lines))
server.shutdown()
```

Output:

```text
{"rid": "req-001", "method": "GET", "path": "/patients/101", "status": 200, "ms": "<100"}
{"rid": "req-002", "method": "POST", "path": "/patients", "status": 201, "ms": "<100"}
{"rid": "req-003", "method": "GET", "path": "/patients/999", "status": 404, "ms": "<100"}
```

### HTTP-A14 · Comparing with urllib

Fetch `/patients/102` with the standard library only (`urllib.request.urlopen` + `json.load`, handling `HTTPError` for 404) and compare the code with
the requests version.

```python
import json
import urllib.error
import urllib.request
base, server = start_api()
with urllib.request.urlopen(f"{base}/patients/102", timeout=5) as resp:
    print(resp.status, json.load(resp)["name"])
try:
    urllib.request.urlopen(f"{base}/patients/999", timeout=5)
except urllib.error.HTTPError as e:
    print(e.code, json.loads(e.read())["error"])
server.shutdown()
```

Output:

```text
200 James Carter
404 patient not found
```

### HTTP-A15 · End-to-end workflow

Script a full workflow against the API: register a new patient, verify they appear in a filtered search, update their insurance, fetch their claims
(none yet), then delete them; assert each step's status code and print a step log.

```python
import requests
base, server = start_api()
log = []
with requests.Session() as s:
    s.headers["Authorization"] = "Bearer amerimed-token"
    r = s.post(f"{base}/patients", json={"name": "Noah Kim", "state": "IL", "insurance": "Self-Pay"}, timeout=5)
    assert r.status_code == 201
    pid = r.json()["patient_id"]
    log.append(("create", r.status_code, pid))
    r = s.get(f"{base}/patients", params={"state": "IL"}, timeout=5)
    assert any(p["patient_id"] == pid for p in r.json()["data"])
    log.append(("search", r.status_code))
    r = s.patch(f"{base}/patients/{pid}", json={"insurance": "Cigna"}, timeout=5)
    assert r.json()["insurance"] == "Cigna"
    log.append(("update", r.status_code))
    r = s.get(f"{base}/claims", timeout=5)
    log.append(("claims", r.status_code, sum(1 for c in r.json() if c.get("patient_id") == pid)))
    r = s.delete(f"{base}/patients/{pid}", timeout=5)
    assert r.status_code == 204
    log.append(("delete", r.status_code))
print(log)
server.shutdown()
```

Output:

```text
[('create', 201, 109), ('search', 200), ('update', 200), ('claims', 200, 0), ('delete', 204)]
```

## Expert

### HTTP-E01 · Sessions (a typed API client with errors and pagination)

Write an `AmeriMedClient(base_url, token=None, timeout=5)` that wraps one `requests.Session`: sets the
`Authorization` header when a token is given, applies a default timeout to **every** request, maps error responses to
exceptions (`NotFound`, `Unauthorized`, and `ApiError(status, body)` for anything else >= 400), and offers
`patient(pid)`, `claims(status=None)` and a generator `iter_patients(per_page=2, **filters)` that follows the API's
`next` links. Use it as a context manager that closes the session.

Acceptance checks:

```python
base, server = start_api()
with AmeriMedClient(base) as api:
    assert [p["patient_id"] for p in api.iter_patients(state="TX")] == [101, 105]
    assert len(list(api.iter_patients(per_page=3))) == 8 and api.pages_fetched == 4
    try:
        api.patient(999); raise AssertionError
    except NotFound:
        pass
    try:
        api.claims(); raise AssertionError
    except Unauthorized:
        pass
with AmeriMedClient(base, token="amerimed-token") as api:
    assert [c["claim_id"] for c in api.claims(status="Denied")] == ["C-5003", "C-5008"]
server.shutdown()
```

```python
import requests

class ApiError(Exception):
    def __init__(self, status, body):
        super().__init__(f"HTTP {status}: {body}")
        self.status, self.body = status, body

class NotFound(ApiError):
    pass

class Unauthorized(ApiError):
    pass

class AmeriMedClient:
    def __init__(self, base_url, token=None, timeout=5):
        self.base, self.timeout = base_url.rstrip("/"), timeout
        self.session = requests.Session()
        self.session.headers["Accept"] = "application/json"
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self.pages_fetched = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.session.close()

    def _get(self, path, **params):
        r = self.session.get(self.base + path, params=params or None, timeout=self.timeout)
        if r.status_code >= 400:
            body = r.json() if r.content else None
            cls = {404: NotFound, 401: Unauthorized}.get(r.status_code, ApiError)
            raise cls(r.status_code, body)
        return r.json()

    def patient(self, pid):
        return self._get(f"/patients/{pid}")

    def claims(self, status=None):
        return self._get("/claims", **({"status": status} if status else {}))

    def iter_patients(self, per_page=2, **filters):
        page = self._get("/patients", page=1, per_page=per_page, **filters)
        while True:
            self.pages_fetched += 1
            yield from page["data"]
            if not page["next"]:
                return
            page = self._get(page["next"])

base, server = start_api()
try:
    with AmeriMedClient(base) as api:
        assert [p["patient_id"] for p in api.iter_patients(state="TX")] == [101, 105]
        assert len(list(api.iter_patients(per_page=3))) == 8 and api.pages_fetched == 4  # 1 + 3 pages
        try:
            api.patient(999)
            raise AssertionError
        except NotFound as e:
            print("NotFound:", e)
        try:
            api.claims()
            raise AssertionError
        except Unauthorized as e:
            print("Unauthorized:", e)
    with AmeriMedClient(base, token="amerimed-token") as api:
        denied = [c["claim_id"] for c in api.claims(status="Denied")]
        print(denied)
        assert denied == ["C-5003", "C-5008"]
finally:
    server.shutdown()
```

Output:

```text
NotFound: HTTP 404: {'error': 'patient not found'}
Unauthorized: HTTP 401: {'error': 'missing or invalid token'}
['C-5003', 'C-5008']
```

### HTTP-E02 · Retries (urllib3 Retry on an HTTPAdapter)

Mount an `HTTPAdapter` with `urllib3.util.Retry` on a session so that GET requests to `/flaky` (which fails with 503
twice, then succeeds) are retried automatically: `total=3`, `status_forcelist=[502, 503, 504]`, a small
`backoff_factor`, `respect_retry_after_header=True`, and `allowed_methods` limited to idempotent methods. Prove that the
call succeeds on the 3rd attempt, that with `total=1` it raises `requests.exceptions.RetryError`, and explain in a
comment why POST must not be retried blindly.

Acceptance checks:

```python
import requests
base, server = start_api()
s = retrying_session(total=3)
r = s.get(base + "/flaky", timeout=5)
assert r.status_code == 200 and r.json()["attempt"] == 3
try:
    retrying_session(total=1).get(base + "/flaky", timeout=5); raise AssertionError
except requests.exceptions.RetryError:
    pass
server.shutdown()
```

```python
import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

def retrying_session(total=3):
    retry = Retry(total=total, status_forcelist=[502, 503, 504], backoff_factor=0.05,
                  respect_retry_after_header=True,
                  # POST is not idempotent: retrying it could create two patients or charge twice
                  allowed_methods=frozenset({"GET", "HEAD", "PUT", "DELETE", "OPTIONS"}))
    s = requests.Session()
    adapter = HTTPAdapter(max_retries=retry)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    return s

base, server = start_api()
try:
    s = retrying_session(total=3)
    r = s.get(base + "/flaky", timeout=5)
    print(r.status_code, r.json())
    assert r.status_code == 200 and r.json()["attempt"] == 3
    try:
        retrying_session(total=1).get(base + "/flaky", timeout=5)
        raise AssertionError
    except requests.exceptions.RetryError as e:
        print("RetryError:", type(e).__name__)
finally:
    server.shutdown()
```

Output:

```text
200 {'ok': True, 'attempt': 3}
RetryError: RetryError
```

### HTTP-E03 · Timeouts (connect vs read, and concurrent requests)

Fetch 6 slow resources (`/slow?seconds=0.4`) **concurrently** with a `ThreadPoolExecutor(max_workers=6)`, giving each
thread its **own** `Session` (sessions are not guaranteed thread-safe; use `threading.local`). Prove the total time is
well under the sequential time. Then show the difference between the connect and read timeout with
`timeout=(3.05, 0.2)` on `/slow?seconds=1`: it raises `requests.exceptions.ReadTimeout`, which you catch and report
along with how long the call actually took.

Acceptance checks:

```python
base, server = start_api()
elapsed, results = fetch_all(base, 6, 0.4)
assert results == [{"ok": True}] * 6 and elapsed < 6 * 0.4 / 2
kind, took = slow_call(base)
assert kind == "ReadTimeout" and took < 0.9
server.shutdown()
```

```python
import threading
import time
from concurrent.futures import ThreadPoolExecutor
import requests

local = threading.local()

def session():
    if not hasattr(local, "session"):
        local.session = requests.Session()
    return local.session

def fetch_all(base, n, seconds):
    def one(_):
        return session().get(f"{base}/slow", params={"seconds": seconds}, timeout=5).json()
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=n) as pool:
        results = list(pool.map(one, range(n)))
    return time.perf_counter() - start, results

def slow_call(base):
    start = time.perf_counter()
    try:
        requests.get(f"{base}/slow", params={"seconds": 1}, timeout=(3.05, 0.2))
        return "ok", time.perf_counter() - start
    except requests.exceptions.ReadTimeout:
        return "ReadTimeout", time.perf_counter() - start

base, server = start_api()
try:
    elapsed, results = fetch_all(base, 6, 0.4)
    print(f"6 x 0.4 s concurrently took {elapsed:.2f} s")
    assert results == [{"ok": True}] * 6 and elapsed < 6 * 0.4 / 2
    kind, took = slow_call(base)
    print(kind, f"after {took:.2f} s")
    assert kind == "ReadTimeout" and took < 0.9
finally:
    server.shutdown()
```

Output:

```text
6 x 0.4 s concurrently took 0.42 s
ReadTimeout after 0.21 s
```

### HTTP-E04 · POST, PUT, PATCH and DELETE (synchronising a local list with the API)

Write `sync(api_base, desired)` that makes the API's patients match a desired list with the **fewest** calls:
POST patients that are new (no `patient_id`), PATCH only the fields that changed, DELETE patients that are no longer
wanted, and leave unchanged ones alone. Read the current state with pagination. Return the list of calls made
(`(method, path)`), then re-read the API and prove it now equals `desired` (ignoring the new ids) with a helper `current(base) -> {patient_id: patient}`.

Acceptance checks:

```python
from amerimed import PATIENTS
base, server = start_api()
desired = [dict(p) for p in PATIENTS if p["patient_id"] not in (106, 108)]
desired[0]["phone"] = "512-555-9999"
desired.append({"name": "Grace Hopper", "dob": "1906-12-09", "state": "NY"})
calls = sync(base, desired)
assert sorted(calls) == [("DELETE", "/patients/106"), ("DELETE", "/patients/108"), ("PATCH", "/patients/101"), ("POST", "/patients")]
after = current(base)
assert len(after) == 7 and after[101]["phone"] == "512-555-9999" and any(p["name"] == "Grace Hopper" for p in after.values())
server.shutdown()
```

```python
import requests
from amerimed import PATIENTS

def current(base):
    out, url = {}, f"{base}/patients?per_page=3"
    while url:
        page = requests.get(url, timeout=5).json()
        out.update({p["patient_id"]: p for p in page["data"]})
        url = base + page["next"] if page["next"] else None
    return out

def sync(base, desired):
    now, calls = current(base), []
    wanted_ids = {d["patient_id"] for d in desired if "patient_id" in d}
    with requests.Session() as s:
        for d in desired:
            if "patient_id" not in d:
                s.post(f"{base}/patients", json=d, timeout=5).raise_for_status()
                calls.append(("POST", "/patients"))
                continue
            changes = {k: v for k, v in d.items() if now[d["patient_id"]].get(k) != v}
            if changes:
                s.patch(f"{base}/patients/{d['patient_id']}", json=changes, timeout=5).raise_for_status()
                calls.append(("PATCH", f"/patients/{d['patient_id']}"))
        for pid in sorted(now.keys() - wanted_ids):
            s.delete(f"{base}/patients/{pid}", timeout=5).raise_for_status()
            calls.append(("DELETE", f"/patients/{pid}"))
    return calls

base, server = start_api()
try:
    desired = [dict(p) for p in PATIENTS if p["patient_id"] not in (106, 108)]
    desired[0]["phone"] = "512-555-9999"
    desired.append({"name": "Grace Hopper", "dob": "1906-12-09", "state": "NY"})
    calls = sync(base, desired)
    print(calls)
    assert sorted(calls) == [("DELETE", "/patients/106"), ("DELETE", "/patients/108"),
                             ("PATCH", "/patients/101"), ("POST", "/patients")]
    after = current(base)
    assert len(after) == 7 and after[101]["phone"] == "512-555-9999"
    assert any(p["name"] == "Grace Hopper" for p in after.values())
    assert sync(base, list(after.values())) == []  # already in sync: no calls
finally:
    server.shutdown()
```

Output:

```text
[('PATCH', '/patients/101'), ('POST', '/patients'), ('DELETE', '/patients/106'), ('DELETE', '/patients/108')]
----------------------------------------
Exception occurred during processing of request from ('127.0.0.1', 52607)
Traceback (most recent call last):
  File "C:\Python314\Lib\socketserver.py", line 697, in process_request_thread
    self.finish_request(request, client_address)
    ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 362, in finish_request
    self.RequestHandlerClass(request, client_address, self)
    ~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 766, in __init__
    self.handle()
    ~~~~~~~~~~~^^
  File "C:\Python314\Lib\http\server.py", line 500, in handle
    self.handle_one_request()
    ~~~~~~~~~~~~~~~~~~~~~~~^^
  File "C:\Python314\Lib\http\server.py", line 488, in handle_one_request
    method()
    ~~~~~~^^
  File "C:\Code\python-assignments\solutions\43_requests.py", line 64, in do_GET
    return self.send(200, {"ok": True})
           ~~~~~~~~~^^^^^^^^^^^^^^^^^^^
  File "C:\Code\python-assignments\solutions\43_requests.py", line 35, in send
    self.wfile.write(data)
    ~~~~~~~~~~~~~~~~^^^^^^
  File "C:\Python314\Lib\socketserver.py", line 845, in write
    self._sock.sendall(b)
    ~~~~~~~~~~~~~~~~~~^^^
ConnectionAbortedError: [WinError 10053] An established connection was aborted by the software in your host machine
----------------------------------------
```

### HTTP-E05 · Testing HTTP code (a fake transport adapter)

Unit tests must not hit real payer APIs. Write a `FakeAdapter(requests.adapters.BaseAdapter)` that returns canned
responses keyed by `(method, url_path)`, records every request (method, URL, headers, JSON body) and can simulate a
`ConnectionError`. Write `fake_session(routes) -> (session, adapter)` that mounts it on a
session for `https://payer.example/` (with an `X-Api-Key: test-key` header) and test an `check_eligibility(session,
patient)` function that POSTs `{"member_id", "dob"}`, returns `"active"`/`"inactive"`, and returns `"unknown"` on
connection errors or 5xx responses.

Acceptance checks:

```python
from amerimed import PATIENTS
s, fake = fake_session({("POST", "/eligibility"): (200, {"status": "active"})})
assert check_eligibility(s, PATIENTS[0]) == "active"
assert fake.requests[0]["json"] == {"member_id": "AM-101", "dob": "1984-03-12"}
assert fake.requests[0]["headers"]["X-Api-Key"] == "test-key"
s2, _ = fake_session({("POST", "/eligibility"): (503, {"error": "down"})})
assert check_eligibility(s2, PATIENTS[0]) == "unknown"
s3, _ = fake_session({("POST", "/eligibility"): ConnectionError("no route")})
assert check_eligibility(s3, PATIENTS[0]) == "unknown"
```

```python
import json
from urllib.parse import urlparse
import requests
from requests.adapters import BaseAdapter
from requests.models import Response
from amerimed import PATIENTS

class FakeAdapter(BaseAdapter):
    def __init__(self, routes):
        super().__init__()
        self.routes, self.requests = routes, []

    def send(self, request, **kwargs):
        body = json.loads(request.body) if request.body else None
        self.requests.append({"method": request.method, "url": request.url,
                              "headers": dict(request.headers), "json": body})
        outcome = self.routes.get((request.method, urlparse(request.url).path))
        if isinstance(outcome, Exception):
            raise requests.exceptions.ConnectionError(str(outcome), request=request)
        status, payload = outcome or (404, {"error": "no fake route"})
        resp = Response()
        resp.status_code, resp.request, resp.url = status, request, request.url
        resp._content = json.dumps(payload).encode()
        resp.headers["Content-Type"] = "application/json"
        return resp

    def close(self):
        pass

def fake_session(routes):
    s = requests.Session()
    s.headers["X-Api-Key"] = "test-key"
    fake = FakeAdapter(routes)
    s.mount("https://payer.example/", fake)
    return s, fake

def check_eligibility(session, patient):
    try:
        r = session.post("https://payer.example/eligibility", timeout=5,
                         json={"member_id": f"AM-{patient['patient_id']}", "dob": patient["dob"]})
    except requests.exceptions.ConnectionError:
        return "unknown"
    if r.status_code >= 500:
        return "unknown"
    r.raise_for_status()
    return "active" if r.json()["status"] == "active" else "inactive"

s, fake = fake_session({("POST", "/eligibility"): (200, {"status": "active"})})
assert check_eligibility(s, PATIENTS[0]) == "active"
print(fake.requests[0])
assert fake.requests[0]["json"] == {"member_id": "AM-101", "dob": "1984-03-12"}
assert fake.requests[0]["headers"]["X-Api-Key"] == "test-key"
s2, _ = fake_session({("POST", "/eligibility"): (503, {"error": "down"})})
assert check_eligibility(s2, PATIENTS[0]) == "unknown"
s3, _ = fake_session({("POST", "/eligibility"): ConnectionError("no route")})
assert check_eligibility(s3, PATIENTS[0]) == "unknown"
```

Output:

```text
{'method': 'POST', 'url': 'https://payer.example/eligibility', 'headers': {'User-Agent': 'python-requests/2.34.2', 'Accept-Encoding': 'gzip, deflate, zstd', 'Accept': '*/*', 'Connection': 'keep-alive', 'X-Api-Key': 'test-key', 'Content-Length': '44', 'Content-Type': 'application/json'}, 'json': {'member_id': 'AM-101', 'dob': '1984-03-12'}}
```
