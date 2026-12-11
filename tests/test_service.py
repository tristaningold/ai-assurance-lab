from lab.service import submit_request
from lab.store import Store
from lab.types import Principal


def test_submit_request_persists_result(tmp_path):
    prompt = "Describe the sample part."
    result = submit_request(Principal("alpha"), "alpha-part-001", prompt, Store(tmp_path))
    assert result is not None, "Submitting a request should return a result"
    assert result.customer_id == "alpha"
    assert result.model_version == "mock-v1"
    assert result.output.startswith("MOCK")
    assert "blue spacer" in result.output

    reopened = Store(tmp_path)
    assert reopened.get_result(result.result_id) == result
    request = reopened.get_request(result.request_id)
    assert (request.customer_id, request.file_id, request.prompt) == (
        "alpha", "alpha-part-001", prompt
    )
