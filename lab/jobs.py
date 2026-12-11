"""Local worker pool with a disk-backed history for each synthetic request."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import current_thread
from uuid import uuid4

from .models import BASELINE
from .service import process_request
from .store import Store
from .types import Job, Request


def run_batch(requests: list[Request], workers: int, store: Store,
              fail_request_id: str | None = None) -> list[Job]:
    if workers < 1:
        raise ValueError("workers must be positive")
    request_ids = {request.request_id for request in requests}
    if len(request_ids) != len(requests):
        raise ValueError("request IDs must be unique within a batch")
    if fail_request_id is not None and fail_request_id not in request_ids:
        raise ValueError("the chosen failure must identify a request in this batch")

    queued = [Job(str(uuid4()), r.request_id, r.customer_id, BASELINE, None, "queued")
              for r in requests]
    for job in queued:
        store.append_job_event(job)

    def execute(job: Job, request: Request) -> Job:
        running = replace(job, worker_id=current_thread().name, status="running")
        store.append_job_event(running)
        reason = None
        if request.request_id == fail_request_id:
            # Simulate an interruption after pickup, before inference or a saved result.
            reason = "injected_processing_failure"
        else:
            try:
                process_request(request, store, model_version=running.model_version)
            except PermissionError:
                reason = "permission_denied"
            except KeyError:
                reason = "unknown_resource"

        final = replace(running, status="succeeded" if reason is None else "failed")
        store.save_job(final)
        store.append_job_event(final, reason)
        return final

    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="worker") as pool:
        return list(pool.map(execute, queued, requests))


def trace_request(request_id: str, store: Store) -> list[dict]:
    """Return this request's events in the order they reached the journal."""
    return store.request_events(request_id)
