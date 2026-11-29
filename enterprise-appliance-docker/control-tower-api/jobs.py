"""Background jobs for long loads, with progress the page can poll. One job at a time per company and service."""
import threading
import time
import traceback
import uuid
from concurrent.futures import ThreadPoolExecutor

from fastapi import HTTPException

_pool = ThreadPoolExecutor(max_workers=8)   # streams run for minutes, so leave room for loads
_lock = threading.Lock()
_jobs = {}        # id -> job dict
_active = {}      # key -> id


class Progress:
    def __init__(self, job):
        self.job = job

    def __call__(self, done, total=None, message=None):
        self.job["done"] = done
        if total is not None:
            self.job["total"] = total
        if message:
            self.job["message"] = message


def start(key, company, label, total, fn):
    """Run fn(progress) in the background. Raises 409 if a job with the same key is still running."""
    with _lock:
        running = _active.get(key)
        if running and _jobs[running]["status"] == "running":
            raise HTTPException(409, f"{_jobs[running]['label']} is still running.")
        job = {"id": uuid.uuid4().hex, "key": key, "company": company, "label": label, "status": "running",
               "done": 0, "total": total, "message": "Starting…", "result": None, "error": None,
               "started": time.time(), "finished": None}
        _jobs[job["id"]] = job
        _active[key] = job["id"]

    def run():
        try:
            job["result"] = fn(Progress(job))
            job["status"] = "done"
            job["message"] = "Done"
        except HTTPException as e:
            job["status"], job["error"] = "failed", e.detail
        except Exception as e:  # noqa: BLE001 - report any failure to the page
            traceback.print_exc()
            job["status"], job["error"] = "failed", f"{type(e).__name__}: {e}"
        finally:
            job["finished"] = time.time()

    _pool.submit(run)
    return public(job)


def public(job):
    elapsed = (job["finished"] or time.time()) - job["started"]
    return {k: job[k] for k in ("id", "key", "label", "status", "done", "total", "message", "result", "error")} | {
        "elapsed": round(elapsed, 1)}


def get(job_id):
    job = _jobs.get(job_id)
    if not job:
        raise HTTPException(404, "Unknown job")
    return public(job)


def running_for(company):
    return [public(j) for j in _jobs.values() if j["company"] == company and j["status"] == "running"]
