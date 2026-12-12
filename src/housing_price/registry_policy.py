"""Проверки происхождения и формат отчётов Registry без зависимости от MLflow."""

import math
import re
from typing import Any

REQUIRED_TAGS = (
    "validation_status",
    "source_commit",
    "data_sha256",
    "quality_report",
    "owner_team",
    "release_status",
)
# Tags, из которых build_manifest берёт поля происхождения и gate.
MANIFEST_TAGS = (
    "prefect_run_id",
    "source_commit",
    "data_sha256",
    "validation_status",
    "mae",
    "maximum_mae",
)
# Всё, что читает выпуск: обязательные tags, автор candidate и поля manifest.
RELEASE_TAGS = tuple(dict.fromkeys((*REQUIRED_TAGS, "candidate_author", *MANIFEST_TAGS)))
SHA_RE = re.compile(r"[0-9a-f]{40}")


class GateRejected(ValueError):
    """Кандидат не прошёл проверку перед регистрацией."""


def missing_tags(tags: dict[str, str], keys: tuple[str, ...]) -> list[str]:
    return [key for key in keys if not tags.get(key)]


def check_tags(version: str, tags: dict[str, str]) -> None:
    """Отказ с перечнем отсутствующих tags вместо KeyError при выпуске."""
    missing = missing_tags(tags, RELEASE_TAGS)
    if missing:
        raise GateRejected(f"У версии {version} нет tags: {', '.join(missing)}")
    if tags["validation_status"] != "passed":
        raise GateRejected(
            f"Версия {version} не прошла проверку tags: "
            f"validation_status={tags['validation_status']}"
        )


def check_reviewed_version(reviewed: str, candidate: str | None) -> None:
    """Выпускается только та версия, на которую candidate указывает и после ревью."""
    if candidate != reviewed:
        raise GateRejected(
            f"Candidate изменился после ревью: reviewed version {reviewed}, candidate {candidate}"
        )


def check_gate(
    summary: dict[str, Any],
    source_commit: str,
    data_sha256: str,
    model_sha256: str,
    maximum_mae: float,
) -> dict[str, Any]:
    if not SHA_RE.fullmatch(source_commit) or summary.get("git_commit") != source_commit:
        raise GateRejected("source_commit должен быть полным SHA из summary")
    if summary.get("git_dirty") != "false":
        raise GateRejected("Prefect run должен происходить из чистого Git checkout")
    if summary.get("prepared_sha256") != data_sha256:
        raise GateRejected("SHA256 подготовленных данных не совпадает с summary")
    if summary.get("model_sha256") != model_sha256:
        raise GateRejected("SHA256 модели не совпадает с summary")
    metrics = summary.get("metrics")
    mae = metrics.get("mae") if isinstance(metrics, dict) else None
    if type(mae) not in (int, float) or not math.isfinite(mae) or mae < 0:
        raise GateRejected("summary должен содержать конечный неотрицательный MAE")
    if not math.isfinite(maximum_mae) or maximum_mae < 0:
        raise GateRejected("Порог MAE должен быть конечным и неотрицательным")
    if summary.get("passed") is not True:
        raise GateRejected(f"Prefect gate отклонил модель: MAE={mae}, порог Registry={maximum_mae}")
    if mae > maximum_mae:
        raise GateRejected(f"MAE={mae} превышает порог Registry={maximum_mae}")
    if not isinstance(summary.get("run_id"), str) or not summary["run_id"]:
        raise GateRejected("В summary отсутствует ID Prefect run")
    return {"passed": True, "mae": mae, "maximum_mae": maximum_mae}


def build_manifest(
    *,
    model_name: str,
    version: str,
    previous: str | None,
    run_id: str,
    tags: dict[str, str],
    status: str,
    approved_by: str,
    reason: str | None = None,
) -> dict[str, Any]:
    missing = missing_tags(tags, MANIFEST_TAGS)
    if missing:
        raise GateRejected(f"Для manifest версии {version} нет tags: {', '.join(missing)}")
    decision = {"status": status, "approved_by": approved_by}
    if reason is not None:
        decision["reason"] = reason
    return {
        "schema_version": "1.0.0",
        "model_name": model_name,
        "model_version": version,
        "previous_champion_version": previous,
        "mlflow_run_id": run_id,
        "prefect_run_id": tags["prefect_run_id"],
        "source_commit": tags["source_commit"],
        "data_sha256": tags["data_sha256"],
        "resolved_model_uri": f"models:/{model_name}/{version}",
        "quality_gate": {
            "passed": tags["validation_status"] == "passed",
            "mae": float(tags["mae"]),
            "maximum_mae": float(tags["maximum_mae"]),
        },
        "decision": decision,
    }


def build_rejection(
    *,
    model_name: str,
    reviewed_version: str,
    observed_candidate: str | None,
    champion_before: str | None,
    champion_after: str | None,
    approved_by: str,
    error: str,
) -> dict[str, Any]:
    """Отчёт об отказе promote: что одобрено, что увидели в Registry и champion до/после."""
    return {
        "schema_version": "1.0.0",
        "model_name": model_name,
        "reviewed_version": reviewed_version,
        "observed_candidate_version": observed_candidate,
        "decision": {"status": "rejected", "approved_by": approved_by, "reason": error},
        "champion_before": champion_before,
        "champion_after": champion_after,
    }
