"""Run one synthetic request from the repository root."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .service import submit_request
from .store import Store
from .types import Principal


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=["request"])
    parser.parse_args()
    store = Store(Path("runtime"))
    result = submit_request(Principal("alpha"), "alpha-part-001", "Describe the sample part.", store)
    print(json.dumps(asdict(store.get_result(result.result_id)), indent=2))


if __name__ == "__main__":
    main()
