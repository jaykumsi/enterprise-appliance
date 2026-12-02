# 43 · requests (HTTP Clients)

[All topics](README.md) · [Practice data](DATA_GUIDE.md) · Study material: [python-libraries/requests](https://github.com/tinitiateprime/python/tree/main/python-libraries/requests)

Subtopics: GET, GET with query parameters, POST, PUT and DELETE; status codes, headers, JSON bodies, timeouts, errors, sessions, retries and authentication.

So that answers run offline, each one starts a tiny local AmeriMed REST API (`start_api()`, shown in the instructor helpers) at `http://127.0.0.1:<port>` with endpoints `/patients`, `/patients/<id>`, `/claims`, `/slow` and `/flaky`. Point your code at that base URL. Install: `pip install requests`.

Put `amerimed.py` in the same folder as your answer file and start with `from amerimed import *` whenever a question uses PATIENTS, ENCOUNTERS, CLAIMS or the other practice data.

Install first: `pip install requests`

## Beginner

### HTTP-B01 · GET

GET `/patients/101` with `requests.get`, print the status code and the patient's name from `response.json()`.

### HTTP-B02 · Status codes

GET a patient that doesn't exist (`/patients/999`). Print the status code, `r.ok`, and the error message from the JSON body.

### HTTP-B03 · GET with params

GET `/patients` with query parameters `params={"state": "TX"}` and print the names. Also print the final URL (`r.url`).

### HTTP-B04 · Response headers

Print the `Content-Type` header of a response and the response's encoding.

### HTTP-B05 · POST

POST a new patient `{"name": "Liam Patel", "state": "TX", "insurance": "Cigna"}` with `json=`. Print the status code, the new id and the `Location`
header.

### HTTP-B06 · PUT

Replace patient 104 with PUT (send a full record) and print the returned email.

### HTTP-B07 · DELETE

DELETE patient 108, then GET it to confirm it's gone (404).

### HTTP-B08 · raise_for_status

Use `r.raise_for_status()` to turn 4xx/5xx responses into exceptions; catch `requests.HTTPError` for `/patients/999`.

### HTTP-B09 · Timeouts

Call `/slow?seconds=2` with `timeout=0.5` and catch `requests.Timeout`. Explain in a comment why every request needs a timeout.

### HTTP-B10 · Connection errors

Request a port where nothing is listening (`http://127.0.0.1:9`) and catch `requests.ConnectionError`.

### HTTP-B11 · Request headers

Send custom headers (`Accept: application/json`, `X-Request-ID: r-101`) to `/echo` and print what the server received.

### HTTP-B12 · Response text vs json

Print `r.text` (raw string) and `r.json()` (parsed) for `/patients/103` and their types.

### HTTP-B13 · Validation errors

POST a patient without a name and print the 422 status and the error message.

### HTTP-B14 · Authentication

GET `/claims` without a token (401), then with header `Authorization: Bearer amerimed-token` (200). Print status codes and the number of claims.

### HTTP-B15 · Elapsed time

Print how long a request took using `r.elapsed` (show only whether it was under 1 second so the output is stable).

## Intermediate

### HTTP-I01 · Sessions

Use a `requests.Session` to reuse connections and default headers (auth token, User-Agent) across several calls. Fetch Denied and Paid claims.

### HTTP-I02 · Pagination

Fetch all patients page by page from `/patients?per_page=3`, following the `next` link until it is null. Print the pages visited and total count.

### HTTP-I03 · PATCH

Update only the phone number of patient 106 with PATCH and show the other fields are unchanged.

### HTTP-I04 · Retries

`/flaky` fails with 503 twice then succeeds. Write a retry loop (max 5 attempts, exponential backoff with tiny sleeps) that only retries 5xx
responses and connection errors.

### HTTP-I05 · Retry with urllib3

Configure automatic retries on a Session with `HTTPAdapter(max_retries=Retry(total=5, status_forcelist=[503], backoff_factor=0))` and call `/flaky`.

### HTTP-I06 · Error handling wrapper

Write `api_get(path)` that returns parsed JSON or raises a custom `ApiError(status, message)` built from the error body, and handles timeouts and
connection errors with clear messages. Test 3 cases.

### HTTP-I07 · Creating many records

Create 3 new patients by POSTing in a loop and collect their new ids; then GET `/patients` and check the total grew by 3.

### HTTP-I08 · Form data vs JSON

Show the difference between `data=` (form-encoded) and `json=`: send both to an endpoint that echoes headers and print the Content-Type each
produced. (Use `requests.Request(...).prepare()` to inspect without sending.)

### HTTP-I09 · Preparing requests

Build and inspect a request without sending it: method, URL with encoded params (`name=Maria Lopez`), headers and body. Then send the prepared
request with a Session.

### HTTP-I10 · Downloading files

Download a large JSON response with `stream=True` and `iter_content(chunk_size=1024)`, writing to a file; print the file size. Close the response.

### HTTP-I11 · Parallel requests

Fetch patients 101-108 concurrently with `ThreadPoolExecutor(max_workers=4)` and a shared Session, and print the names in id order.

### HTTP-I12 · Auth classes

Write a custom `requests.auth.AuthBase` subclass `BearerAuth(token)` and use `auth=BearerAuth(...)` on a request to `/claims`.

### HTTP-I13 · Response hooks

Use a response hook (`hooks={"response": fn}`) on a Session to log method, URL path and status for every request.

### HTTP-I14 · Base URL client

Write a small `AmeriMedClient(base_url, token)` class wrapping a Session with methods `get_patient`, `find_patients(**filters)`, `create_patient` and
`claims(status=None)`. Use it end to end.

### HTTP-I15 · Timeout tuple

Use separate connect and read timeouts `timeout=(1, 0.3)`: the connect succeeds but `/slow?seconds=1` exceeds the read timeout. Catch
`requests.ReadTimeout`.

## Advanced

### HTTP-A01 · Testing with a fake transport

Unit-test client code without any server by mounting a custom `requests.adapters.BaseAdapter` that returns canned `requests.Response` objects for
given URLs. Test `get_patient_name(session, pid)` for 200 and 404 cases.

### HTTP-A02 · Rate limiting the client

Implement a client-side rate limiter (token bucket: 5 requests per second, fake clock) wrapped around a Session's `request` method, and show the
calls that would have to wait.

### HTTP-A03 · Idempotency keys

POST is not idempotent: retrying after a timeout could create duplicates. Implement client-side idempotency: send an `Idempotency-Key` header and
show (with a fake server dict) that a retried POST with the same key returns the original result instead of creating a second patient.

### HTTP-A04 · Circuit breaker

Wrap API calls in a circuit breaker: after 3 consecutive failures (5xx or connection errors) stop calling for a cooldown period (fake clock), then
allow one trial call (half-open). Drive it with `/flaky` and a dead port.

### HTTP-A05 · Bulk sync

Synchronise a local CSV of patient contact updates to the API: for each row PATCH only changed fields (compare with GET), collect results
(updated/unchanged/not found) and print a summary. Use a Session.

### HTTP-A06 · Async alternative

The same fan-out with asyncio: since requests is blocking, use `asyncio.to_thread` + a Semaphore(3) to fetch patients 101-108 concurrently from
async code, preserving order.

### HTTP-A07 · Caching responses

Add a simple client-side cache with time-to-live to GET requests (dict keyed by URL+params, fake clock) and count how many real network calls were
made for repeated lookups.

### HTTP-A08 · Respecting Retry-After

When the server answers 503 with a `Retry-After` header, wait that many seconds (capped) before retrying. Implement it for `/flaky` and record the
waits (the test server sends `Retry-After: 0`).

### HTTP-A09 · Security practices

Show secure defaults: never disable TLS verification in production (`verify=False` warns), keep tokens out of URLs/logs (redact `Authorization` when
logging a prepared request), and set timeouts. Write `redacted(prepared)` that returns a loggable dict.

### HTTP-A10 · Contract checks

Validate API responses against a JSON Schema in the client (fail fast if the server changes its contract). Validate `/patients/101` and a modified
response missing `name`.

### HTTP-A11 · Streaming JSON lines

Consume a large JSON Lines download with `stream=True` and `iter_lines()`, processing one record at a time. (Serve a JSON Lines file with a local
`http.server` instance of your own built from 5,000 claim records.)

### HTTP-A12 · Optimistic concurrency

Prevent lost updates with ETags: simulate a server that returns an `ETag` (version) and rejects a PUT with a stale `If-Match` (412). Two clients
read version 1; the first update succeeds, the second gets 412, re-reads and retries.

### HTTP-A13 · Structured logging of calls

Instrument a Session so every call logs a JSON line with method, path, status, duration (ms, rounded to a bucket so output is stable) and request id
(generated per call and sent as `X-Request-ID`).

### HTTP-A14 · Comparing with urllib

Fetch `/patients/102` with the standard library only (`urllib.request.urlopen` + `json.load`, handling `HTTPError` for 404) and compare the code with
the requests version.

### HTTP-A15 · End-to-end workflow

Script a full workflow against the API: register a new patient, verify they appear in a filtered search, update their insurance, fetch their claims
(none yet), then delete them; assert each step's status code and print a step log.
