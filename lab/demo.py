"""Run one synthetic request from the repository root."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .service import get_result, submit_request
from .store import Store
from .types import Principal


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=["request", "isolation"])
    args = parser.parse_args()
    store = Store(Path("runtime"))
    alpha = Principal("alpha")
    result = submit_request(alpha, "alpha-part-001", "Describe the sample part.", store)
    owner_copy = get_result(alpha, result.result_id, store)
    if args.scenario == "request":
        print(json.dumps(asdict(owner_copy), indent=2))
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
