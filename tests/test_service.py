import pytest

from lab.service import get_result, submit_request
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


@pytest.fixture
def alpha_result(tmp_path):
    store = Store(tmp_path)
    result = submit_request(Principal("alpha"), "alpha-part-001", "Describe the sample part.", store)
    return store, result


def test_owner_can_read_result(alpha_result):
    store, original = alpha_result
    assert get_result(Principal("alpha"), original.result_id, store) == original


def test_other_customer_cannot_read_result(alpha_result):
    store, original = alpha_result
    with pytest.raises(PermissionError):
        get_result(Principal("beta"), original.result_id, store)


def test_forged_file_reference_is_denied(tmp_path):
    with pytest.raises(PermissionError):
        submit_request(Principal("beta"), "alpha-part-001", "This is my file.", Store(tmp_path))
    assert not list(tmp_path.rglob("*.json"))


def test_missing_result_is_not_returned(tmp_path):
    with pytest.raises(KeyError):
        get_result(Principal("alpha"), "00000000-0000-4000-8000-000000000001", Store(tmp_path))
