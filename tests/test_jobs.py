import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

import pytest

from lab.store import Store
from lab.types import Request


PROJECT = Path(__file__).resolve().parents[1]


@pytest.fixture
def batch(tmp_path):
    from lab.jobs import run_batch

    requests = [
        Request(str(uuid4()), "alpha", "alpha-part-001", f"SYNTHETIC-PROMPT-{i:02}")
        for i in range(20)
    ]
    failed_request = requests[7]
    store = Store(tmp_path)
    jobs = run_batch(requests, workers=4, store=store, fail_request_id=failed_request.request_id)
    return store, requests, failed_request, jobs


def test_all_jobs_finish_with_terminal_status(batch):
    from lab.jobs import trace_request

    store, requests, _, jobs = batch
    assert len(jobs) == len({job.job_id for job in jobs}) == 20
    assert {job.request_id for job in jobs} == {request.request_id for request in requests}
    assert Counter(job.status for job in jobs) == {"succeeded": 19, "failed": 1}

    event_ids = set()
    workers = set()
    for job in jobs:
        events = trace_request(job.request_id, store)
        assert [event["status"] for event in events] == ["queued", "running", job.status]
        assert events[0]["worker_id"] is None
        assert job.worker_id and events[1]["worker_id"] == events[2]["worker_id"] == job.worker_id
        workers.add(job.worker_id)
        for event in events:
            assert event["event_id"] and event["event_id"] not in event_ids
            event_ids.add(event["event_id"])
            assert event["job_id"] == job.job_id
            assert event["request_id"] == job.request_id
            assert event["customer_id"] == job.customer_id == "alpha"
            assert event["model_version"] == job.model_version == "mock-v1"
        times = [datetime.fromisoformat(event["timestamp"]) for event in events]
        assert all(t.utcoffset() == timedelta(0) for t in times)
        assert times == sorted(times)
    # A pool of four limits concurrency; scheduling may use fewer workers.
    assert 1 <= len(workers) <= 4


def test_failed_worker_leaves_evidence(batch):
    from lab.jobs import trace_request

    store, _, failed_request, jobs = batch
    failed = [job for job in jobs if job.status == "failed"]
    assert [job.request_id for job in failed] == [failed_request.request_id]
    trace = trace_request(failed_request.request_id, store)
    assert trace[-1]["reason"] == "injected_processing_failure"
    assert sum(job.status == "succeeded" for job in jobs) == 19


def test_event_records_omit_payloads(batch):
    from lab.jobs import trace_request

    store, requests, _, _ = batch
    for request in requests:
        events = trace_request(request.request_id, store)
        for event in events:
            assert not ({"prompt", "content", "output"} & event.keys())
    # Inspect the journal itself as well as the reader's view of it. An output filter
    # could otherwise hide prompt text copied into the persistent event log.
    journal = (store.root / "events.jsonl").read_text(encoding="utf-8")
    assert all(request.prompt not in journal for request in requests)
    assert "A blue spacer for a tabletop display." not in journal
    assert "MOCK |" not in journal


@pytest.mark.parametrize(("inject_failure", "terminal"), [(False, "succeeded"), (True, "failed")])
def test_history_survives_worker_shutdown(tmp_path, inject_failure, terminal):
    # The two commands share a directory and a request ID, but no objects or process.
    request_id = str(uuid4())
    common = """
import json, sys
from pathlib import Path
from lab.jobs import run_batch, trace_request
from lab.store import Store
from lab.types import Request
store = Store(Path(sys.argv[1]))
request_id = sys.argv[2]
"""
    writer = common + """
request = Request(request_id, "alpha", "alpha-part-001", "Synthetic quiet baseline")
jobs = run_batch([request], workers=1, store=store, fail_request_id=request_id if sys.argv[3] == "fail" else None)
print(jobs[0].job_id)
"""
    reader = common + """
print(json.dumps(trace_request(request_id, store)))
"""
    def run(code):
        result = subprocess.run(
            [sys.executable, "-c", code, str(tmp_path), request_id, "fail" if inject_failure else "ok"],
            cwd=PROJECT, capture_output=True, text=True, check=True,
        )
        return result.stdout.strip()

    job_id = run(writer)
    events = json.loads(run(reader))
    assert [event["status"] for event in events] == ["queued", "running", terminal]
    assert all(event["request_id"] == request_id and event["job_id"] == job_id for event in events)
    if inject_failure:
        assert events[-1]["reason"] == "injected_processing_failure"
    else:
        [result_path] = (tmp_path / "results").glob("*.json")
        result = json.loads(result_path.read_text(encoding="utf-8"))
        assert result["request_id"] == request_id
        assert result["model_version"] == events[-1]["model_version"]
