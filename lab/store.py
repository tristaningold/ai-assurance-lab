import json
from dataclasses import asdict
from pathlib import Path
from uuid import UUID

from .types import Request, Result


class Store:
    def __init__(self, root: Path):
        self.root = root

    def _path(self, collection: str, record_id: str) -> Path:
        return self.root / collection / f"{UUID(record_id)}.json"

    def _write(self, path: Path, record: Request | Result) -> None:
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
