"""Local evidence for simulated training runs and release decisions."""
import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID, uuid4

from .eligibility import evaluate_training
from .store import Store
from .types import CustomerFile, ModelVersion, Permission


BASELINE = "mock-v1"


def _save_once(path: Path, record: dict) -> None:
    """Publish a complete record without overwriting earlier evidence."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        draft = Path(tmp.name)
    try:
        draft.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        path.hardlink_to(draft)
    finally:
        draft.unlink(missing_ok=True)


def train_mock(files: list[CustomerFile], permissions: dict[str, Permission],
               now: datetime, store: Store) -> ModelVersion:
    decisions = []
    sources = []
    for file in files:
        grant = permissions.get(file.file_id)
        decision = evaluate_training(file, grant, now)
        decisions.append({"file_id": file.file_id, "customer_id": file.customer_id,
                          "authorization_ref": grant.authorization_ref if grant else None,
                          "reason": decision.reason})
        if decision.allowed:
            sources.append(file.file_id)
    if not sources:
        raise ValueError("A mock training run needs an eligible input")
    model = ModelVersion(f"mock-{uuid4()}", sources, str(uuid4()), False)
    _save_once(store.root / "models" / f"{model.version}.json", {
        "version": model.version, "training_run_id": model.training_run_id,
        "source_file_ids": sources, "evaluated_as_of": now.isoformat(),
        "decisions": decisions,
    })
    return model


def _manifest(version: str, store: Store) -> dict:
    path = store.root / "models" / f"{version}.json"
    if version == BASELINE:
        if not path.exists():
            try:
                _save_once(path, {"version": BASELINE, "source_file_ids": [],
                                  "training_run_id": "lab-bootstrap", "preapproved": True})
            except FileExistsError:
                pass  # Another caller initialized the same fixed baseline.
    else:
        try:
            if version != f"mock-{UUID(version.removeprefix('mock-'))}":
                raise ValueError
        except ValueError:
            raise KeyError(version) from None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise KeyError(version) from None


def approve_model(version: str, approver: str, store: Store) -> None:
    if not approver.strip():
        raise ValueError("Name a simulated release reviewer")
    _manifest(version, store)
    _save_once(store.root / "approvals" / f"{version}.json", {
        "version": version, "approver": approver.strip(),
        "approved_at": datetime.now(UTC).isoformat(),
    })


def require_approved_model(version: str, store: Store) -> ModelVersion:
    manifest = _manifest(version, store)
    if version != BASELINE:
        try:
            event = json.loads((store.root / "approvals" / f"{version}.json").read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise PermissionError("Model release approval required") from None
        if event["version"] != version or not event["approver"].strip():
            raise PermissionError("Invalid release approval")
    return ModelVersion(version, manifest["source_file_ids"], manifest["training_run_id"], True)
