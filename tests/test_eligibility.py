from dataclasses import replace
from datetime import UTC, datetime

import pytest

from lab.eligibility import evaluate_training
from lab.service import get_result, submit_request
from lab.store import Store
from lab.types import CustomerFile, Eligibility, Permission, Principal


NOW = datetime(2030, 1, 1, tzinfo=UTC)
FILE = CustomerFile("alpha-part-001", "alpha", "A blue spacer for a tabletop display.")
GRANT = Permission(FILE.file_id, "alpha", True, datetime(2031, 1, 1, tzinfo=UTC), "demo-grant")


@pytest.mark.parametrize(("permission", "allowed", "reason"), [
    (GRANT, True, "approved"),
    (replace(GRANT, training_allowed=False), False, "restricted"),
    (None, False, "missing_permission"),
    (replace(GRANT, expires_at=datetime(2029, 1, 1, tzinfo=UTC)), False, "expired"),
    (replace(GRANT, expires_at=NOW), False, "expired"),
    (replace(GRANT, expires_at=None), False, "missing_expiry"),
    (replace(GRANT, authorization_ref=" "), False, "missing_authorization"),
    (replace(GRANT, customer_id="beta"), False, "customer_mismatch"),
    (replace(GRANT, file_id="other"), False, "file_mismatch"),
    (replace(GRANT, training_allowed=None), False, "unknown_permission"),
    (replace(GRANT, training_allowed="true"), False, "unknown_permission"),
])
def test_training_permission_matrix(permission, allowed, reason):
    assert evaluate_training(FILE, permission, NOW) == Eligibility(allowed, reason)


@pytest.mark.parametrize(("now", "expiry"), [
    (NOW.replace(tzinfo=None), GRANT.expires_at),
    (NOW, GRANT.expires_at.replace(tzinfo=None)),
])
def test_naive_time_is_rejected(now, expiry):
    with pytest.raises(ValueError):
        evaluate_training(FILE, replace(GRANT, expires_at=expiry), now)


@pytest.mark.parametrize(("permission", "reason"), [
    (None, "missing_permission"),
    (replace(GRANT, training_allowed=False), "restricted"),
])
def test_alpha_gets_answer_while_training_is_denied(tmp_path, permission, reason):
    alpha = Principal("alpha")
    store = Store(tmp_path)
    result = submit_request(alpha, FILE.file_id, "Describe the sample part.", store)
    answer = get_result(alpha, result.result_id, store)
    assert store.get_request(answer.request_id).file_id == FILE.file_id
    assert answer.customer_id == FILE.customer_id
    assert FILE.content in answer.output
    assert evaluate_training(FILE, permission, NOW) == Eligibility(False, reason)
