"""Run one synthetic request from the repository root."""
import argparse
import json
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from .eligibility import evaluate_training
from .service import FILES, get_result, submit_request
from .store import Store
from .types import CustomerFile, Permission, Principal


def show_training_decisions() -> None:
    now = datetime(2030, 1, 1, tzinfo=UTC)
    print(f"Training decisions as of {now.date()} UTC")
    records = json.loads(FILES.with_name("permissions.json").read_text(encoding="utf-8"))
    permissions = {}
    for record in records:
        if record["expires_at"] is not None:
            record["expires_at"] = datetime.fromisoformat(record["expires_at"])
        grant = Permission(**record)
        permissions[grant.file_id] = grant
    for file_id, source in json.loads(FILES.read_text(encoding="utf-8")).items():
        file = CustomerFile(file_id=file_id, **source)
        decision = evaluate_training(file, permissions.get(file_id), now)
        print(f"{file_id}: {'eligible' if decision.allowed else 'excluded'} ({decision.reason})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=["request", "isolation", "eligibility"])
    args = parser.parse_args()
    store = Store(Path("runtime"))
    alpha = Principal("alpha")
    result = submit_request(alpha, "alpha-part-001", "Describe the sample part.", store)
    owner_copy = get_result(alpha, result.result_id, store)
    if args.scenario == "request":
        print(json.dumps(asdict(owner_copy), indent=2))
        return

    if args.scenario == "eligibility":
        print(f"Alpha's answer for alpha-part-001: {owner_copy.output}")
        show_training_decisions()
        return

    print(f"Result ID: {result.result_id}")
    print(f"Alpha: allowed | {owner_copy.output}")
    try:
        get_result(Principal("beta"), result.result_id, store)
    except PermissionError:
        print("Beta: denied")
    else:
        raise SystemExit("Isolation check failed: Beta received Alpha's result")


if __name__ == "__main__":
    main()
