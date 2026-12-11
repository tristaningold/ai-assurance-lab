import json
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from uuid import UUID, uuid4

from .types import Job, Request, Result


_journal_lock = Lock()


class Store:
    def __init__(self, root: Path):
        self.root = root

    def _path(self, collection: str, record_id: str) -> Path:
        return self.root / collection / f"{UUID(record_id)}.json"

    def _write(self, path: Path, record: Request | Result | Job) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as output:
            output.write(json.dumps(asdict(record), indent=2) + "\n")

    def save_request(self, request: Request) -> None:
        self._write(self._path("requests", request.request_id), request)

    def save_result(self, result: Result) -> None:
        self._write(self._path("results", result.result_id), result)

    def get_request(self, request_id: str) -> Request:
        data = self._path("requests", request_id).read_text(encoding="utf-8")
        return Request(**json.loads(data))

    def get_result(self, result_id: str) -> Result:
        data = self._path("results", result_id).read_text(encoding="utf-8")
        return Result(**json.loads(data))

    def save_job(self, job: Job) -> None:
        self._write(self._path("jobs", job.job_id), job)

    def get_job(self, job_id: str) -> Job:
        data = self._path("jobs", job_id).read_text(encoding="utf-8")
        return Job(**json.loads(data))

    def append_job_event(self, job: Job, reason: str | None = None) -> None:
        # Job contains identifiers and status only. Request/result payloads stay separate.
        with _journal_lock:
            event = {**asdict(job), "event_id": str(uuid4()), "timestamp": datetime.now(UTC).isoformat()}
            if reason is not None:
                event["reason"] = reason
            self.root.mkdir(parents=True, exist_ok=True)
            with (self.root / "events.jsonl").open("a", encoding="utf-8") as journal:
                journal.write(json.dumps(event) + "\n")

    def request_events(self, request_id: str) -> list[dict]:
        path = self.root / "events.jsonl"
        with _journal_lock:
            if not path.exists():
                return []
            with path.open(encoding="utf-8") as journal:
                return [event for event in map(json.loads, journal) if event["request_id"] == request_id]
