import json
from types import SimpleNamespace

import pytest

from housing_price.registry_policy import (
    MANIFEST_TAGS,
    RELEASE_TAGS,
    REQUIRED_TAGS,
    GateRejected,
    build_manifest,
    build_rejection,
    check_reviewed_version,
    check_tags,
)

COMMIT = "b" * 40
MODEL = "team-04-housing-price-regressor"
MANIFEST_KEYS = {
    "schema_version",
    "model_name",
    "model_version",
    "previous_champion_version",
    "mlflow_run_id",
    "prefect_run_id",
    "source_commit",
    "data_sha256",
    "resolved_model_uri",
    "quality_gate",
    "decision",
}


def version_tags(**changes):
    tags = {
        "validation_status": "passed",
        "source_commit": COMMIT,
        "data_sha256": "data-sha",
        "quality_report": "run-summary.json",
        "owner_team": "team-04",
        "release_status": "candidate",
        "candidate_author": "NGHtCONTROLA",
        "prefect_run_id": "prefect-run-a",
        "model_sha256": "model-sha",
        "mae": "53722.5",
        "maximum_mae": "100000.0",
    }
    tags.update(changes)
    return tags


def manifest(**changes):
    options = {
        "model_name": MODEL,
        "version": "1",
        "previous": None,
        "run_id": "mlflow-run-a",
        "tags": version_tags(),
        "status": "approved",
        "approved_by": "reviewer",
    }
    options.update(changes)
    return build_manifest(**options)


def test_release_tags_cover_required_author_and_manifest_tags():
    assert set(REQUIRED_TAGS) <= set(RELEASE_TAGS)
    assert set(MANIFEST_TAGS) <= set(RELEASE_TAGS)
    assert "candidate_author" in RELEASE_TAGS
    assert len(RELEASE_TAGS) == len(set(RELEASE_TAGS))


def test_complete_tags_pass():
    check_tags("1", version_tags())


@pytest.mark.parametrize("key", RELEASE_TAGS)
@pytest.mark.parametrize("value", [None, ""])
def test_missing_or_empty_tag_is_named(key, value):
    tags = version_tags()
    if value is None:
        del tags[key]
    else:
        tags[key] = value
    with pytest.raises(GateRejected, match=f"У версии 1 нет tags: {key}$"):
        check_tags("1", tags)


def test_all_missing_tags_are_listed():
    tags = version_tags()
    del tags["candidate_author"], tags["mae"]
    with pytest.raises(GateRejected, match="нет tags: candidate_author, mae$"):
        check_tags("2", tags)


def test_failed_validation_status_is_rejected():
    with pytest.raises(GateRejected, match="validation_status=failed"):
        check_tags("1", version_tags(validation_status="failed"))


def test_manifest_has_exact_fields_both_run_ids_and_exact_uri():
    result = manifest(previous="1", version="2", run_id="mlflow-run-b")

    assert set(result) == MANIFEST_KEYS
    assert result["mlflow_run_id"] == "mlflow-run-b"
    assert result["prefect_run_id"] == "prefect-run-a"
    assert result["resolved_model_uri"] == f"models:/{MODEL}/2"
    assert "@" not in result["resolved_model_uri"]
    assert result["previous_champion_version"] == "1"
    assert result["quality_gate"] == {"passed": True, "mae": 53722.5, "maximum_mae": 100000.0}
    assert json.loads(json.dumps(result)) == result


def test_manifest_excludes_tags_outside_its_schema():
    tags = version_tags(api_token="must-not-appear", note="extra")
    serialized = json.dumps(manifest(tags=tags))

    for value in ("must-not-appear", "extra", "model-sha", "NGHtCONTROLA", "run-summary.json"):
        assert value not in serialized


def test_manifest_gate_follows_validation_status():
    result = manifest(tags=version_tags(validation_status="failed"))
    assert result["quality_gate"]["passed"] is False


def test_manifest_decision_keeps_reason_only_when_given():
    assert manifest()["decision"] == {"status": "approved", "approved_by": "reviewer"}
    rolled_back = manifest(status="rolled_back", reason="drill")
    assert rolled_back["decision"] == {
        "status": "rolled_back",
        "approved_by": "reviewer",
        "reason": "drill",
    }


@pytest.mark.parametrize("key", MANIFEST_TAGS)
def test_manifest_rejects_missing_tag(key):
    tags = version_tags()
    del tags[key]
    with pytest.raises(GateRejected, match=f"Для manifest версии 1 нет tags: {key}$"):
        manifest(tags=tags)


def test_reviewed_version_must_match_candidate():
    check_reviewed_version("1", "1")
    with pytest.raises(GateRejected, match="reviewed version 1, candidate 2$"):
        check_reviewed_version("1", "2")
    with pytest.raises(GateRejected, match="candidate None$"):
        check_reviewed_version("1", None)


def test_rejection_report_fields():
    assert build_rejection(
        model_name=MODEL,
        reviewed_version="1",
        observed_candidate="2",
        champion_before="1",
        champion_after="1",
        approved_by="reviewer",
        error="Candidate изменился после ревью",
    ) == {
        "schema_version": "1.0.0",
        "model_name": MODEL,
        "reviewed_version": "1",
        "observed_candidate_version": "2",
        "decision": {
            "status": "rejected",
            "approved_by": "reviewer",
            "reason": "Candidate изменился после ревью",
        },
        "champion_before": "1",
        "champion_after": "1",
    }


class FakeRegistry:
    """Минимальный MlflowClient: версии с tags и aliases, запись всех изменений."""

    def __init__(self, versions, aliases):
        self.versions = versions
        self.aliases = dict(aliases)
        self.changes = []

    def get_model_version(self, name, version):
        return SimpleNamespace(
            version=version, run_id=f"mlflow-run-{version}", tags=self.versions[version]
        )

    def get_model_version_by_alias(self, name, alias):
        return SimpleNamespace(version=int(self.aliases[alias]))

    def set_registered_model_alias(self, name, alias, version):
        self.changes.append(("alias", alias, version))
        self.aliases[alias] = version

    def set_model_version_tag(self, name, version, key, value):
        self.changes.append(("tag", version, key, value))


@pytest.fixture
def registry(monkeypatch):
    module = pytest.importorskip("housing_price.registry")
    monkeypatch.setattr(module, "smoke_uri", lambda uri: [250000.0])
    return module


def released_a_then_registered_b(**b_tags):
    a = version_tags(release_status="approved")
    b = version_tags(prefect_run_id="prefect-run-b", **b_tags)
    return FakeRegistry({"1": a, "2": b}, {"champion": "1", "candidate": "2"})


def test_stale_reviewed_version_is_rejected_and_champion_kept(registry, tmp_path):
    client = released_a_then_registered_b()
    output = tmp_path / "stale.json"

    with pytest.raises(GateRejected, match="Candidate изменился после ревью"):
        registry.release(
            client, model_name=MODEL, version="1", approved_by="reviewer", output=output
        )

    assert client.aliases == {"champion": "1", "candidate": "2"}
    assert client.changes == []
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["reviewed_version"] == "1"
    assert report["observed_candidate_version"] == "2"
    assert report["champion_before"] == report["champion_after"] == "1"
    assert report["decision"]["status"] == "rejected"
    assert "reviewed version 1, candidate 2" in report["decision"]["reason"]


def test_missing_author_tag_is_rejected_before_alias_change(registry, tmp_path):
    client = released_a_then_registered_b()
    del client.versions["2"]["candidate_author"]
    output = tmp_path / "missing.json"

    with pytest.raises(GateRejected, match="нет tags: candidate_author"):
        registry.release(
            client, model_name=MODEL, version="2", approved_by="reviewer", output=output
        )

    assert client.changes == []
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["observed_candidate_version"] == "2"
    assert report["champion_after"] == "1"


def test_reviewed_candidate_is_released_with_manifest(registry, tmp_path):
    client = released_a_then_registered_b()
    output = tmp_path / "release-b.json"

    result = registry.release(
        client, model_name=MODEL, version="2", approved_by="reviewer", output=output
    )

    assert client.aliases["champion"] == "2"
    assert ("tag", "2", "release_status", "approved") in client.changes
    assert json.loads(output.read_text(encoding="utf-8")) == result
    assert set(result) == MANIFEST_KEYS | {"champion_version", "smoke_prediction"}
    assert result["mlflow_run_id"] == "mlflow-run-2"
    assert result["prefect_run_id"] == "prefect-run-b"
    assert result["resolved_model_uri"] == f"models:/{MODEL}/2"
    assert result["previous_champion_version"] == "1"
