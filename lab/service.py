import json
from pathlib import Path
from uuid import uuid4

from .models import BASELINE, require_approved_model
from .store import Store
from .types import Principal, Request, Result


FILES = Path(__file__).resolve().parent.parent / "fixtures" / "files.json"


def submit_request(principal: Principal, file_id: str, prompt: str, store: Store,
                   *, model_version: str = BASELINE) -> Result:
    request = Request(str(uuid4()), principal.customer_id, file_id, prompt)
    return process_request(request, store, model_version=model_version)


def process_request(request: Request, store: Store, *, model_version: str = BASELINE) -> Result:
    """Process the supplied request without replacing its correlation ID."""
    source = json.loads(FILES.read_text(encoding="utf-8"))[request.file_id]
    if source["customer_id"] != request.customer_id:
        raise PermissionError("Access denied")
    serving_model = require_approved_model(model_version, store)
    result = Result(
        result_id=str(uuid4()),
        request_id=request.request_id,
        customer_id=request.customer_id,
        model_version=serving_model.version,
        output=f"MOCK | {request.prompt} | {source['content']}",
    )
    store.save_request(request)
    store.save_result(result)
    return result


def get_result(principal: Principal, result_id: str, store: Store) -> Result:
    try:
        result = store.get_result(result_id)
    except FileNotFoundError:
        raise KeyError(result_id) from None
    if result.customer_id != principal.customer_id:
        raise PermissionError("Access denied")
    return result
