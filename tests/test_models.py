import json
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from lab.eligibility import evaluate_training
from lab.models import approve_model, require_approved_model, train_mock
from lab.service import submit_request
from lab.store import Store
from lab.types import CustomerFile, Permission, Principal


NOW = datetime(2030, 1, 1, tzinfo=UTC)
TILE = CustomerFile("alpha-part-002", "alpha", "A green display tile.")
SPACER = CustomerFile("alpha-part-001", "alpha", "A blue spacer for a tabletop display.")
GRANT = Permission(TILE.file_id, "alpha", True, datetime(2031, 1, 1, tzinfo=UTC), "record-2")


def test_training_lineage_excludes_restricted_file(tmp_path):
    grants = {TILE.file_id: GRANT, SPACER.file_id: replace(
        GRANT, file_id=SPACER.file_id, training_allowed=False)}
    model = train_mock([SPACER, TILE], grants, NOW, Store(tmp_path))
    assert model.source_file_ids == [TILE.file_id]
    assert model.training_run_id and not model.approved
    manifest = json.loads((tmp_path / "models" / f"{model.version}.json").read_text())
    assert manifest["training_run_id"] == model.training_run_id
    assert [(d["file_id"], d["reason"]) for d in manifest["decisions"]] == [
        (SPACER.file_id, "restricted"), (TILE.file_id, "approved")]
    assert manifest["decisions"][1]["authorization_ref"] == "record-2"


def test_permission_is_rechecked_at_run_time(tmp_path):
    earlier = replace(GRANT, file_id=SPACER.file_id)
    assert evaluate_training(SPACER, earlier, NOW).allowed
    grants = {TILE.file_id: GRANT, SPACER.file_id: replace(earlier, training_allowed=False)}
    model = train_mock([TILE, SPACER], grants, NOW, Store(tmp_path))
    assert model.source_file_ids == [TILE.file_id]


@pytest.fixture
def candidate(tmp_path):
    return train_mock([TILE], {TILE.file_id: GRANT}, NOW, Store(tmp_path))


def serve(version, store):
    return submit_request(Principal("alpha"), TILE.file_id, "Describe it.", store, model_version=version)


def test_unapproved_model_cannot_serve(candidate, tmp_path):
    with pytest.raises(PermissionError):
        require_approved_model(candidate.version, Store(tmp_path))
    with pytest.raises(PermissionError):
        serve(candidate.version, Store(tmp_path))
    assert not list((tmp_path / "results").glob("*.json"))


def test_approved_model_can_serve(candidate, tmp_path):
    approve_model(candidate.version, "release-reviewer", Store(tmp_path))
    result = serve(candidate.version, Store(tmp_path))
    assert Store(tmp_path).get_result(result.result_id).model_version == candidate.version
    assert require_approved_model(candidate.version, Store(tmp_path)).approved


def test_release_records_approver(candidate, tmp_path):
    with pytest.raises(ValueError):
        approve_model(candidate.version, "  ", Store(tmp_path))
    approve_model(candidate.version, "release-reviewer", Store(tmp_path))
    event = json.loads((tmp_path / "approvals" / f"{candidate.version}.json").read_text())
    assert event["approver"] == "release-reviewer"
    assert event["version"] == candidate.version
    assert datetime.fromisoformat(event["approved_at"]).utcoffset() is not None


def test_unknown_version_cannot_be_approved_or_served(tmp_path):
    unknown = "mock-00000000-0000-4000-8000-000000000001"
    with pytest.raises(KeyError):
        approve_model(unknown, "release-reviewer", Store(tmp_path))
    with pytest.raises(KeyError):
        serve(unknown, Store(tmp_path))
