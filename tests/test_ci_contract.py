"""Статический контракт CI (ЛР8, issue #77): структура YAML и файлы сборки.

Тесты проверяют декларацию workflow, а не поведение GitHub Actions. Настоящие зеленый
и отрицательный runs дополняют эту раннюю защиту от регресса. Контракт включает тег
github.sha у container и artifact quality/container с run_id и хранением 14 дней.
Gates не могут скрывать ошибки через continue-on-error.
"""

import re
import shlex
from itertools import pairwise
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
# PyYAML с правилами YAML 1.1 читает ключ on как булево True.
EVENTS = WORKFLOW.get("on", WORKFLOW.get(True))
JOBS = WORKFLOW["jobs"]
CODE_JOBS = ("quality", "pipeline", "container")
QUALITY_GATES = (
    "Lint",
    "Check formatting",
    "Validate data contract",
    "Run tests",
    "Export OpenAPI",
    "Smoke training",
)


def action_steps(job_name: str, action: str) -> list[dict]:
    return [
        step
        for step in JOBS[job_name]["steps"]
        if step.get("uses", "").startswith(f"actions/{action}@")
    ]


def scalar_strings(value):
    """Строковые значения YAML без комментариев и имен ключей."""
    if isinstance(value, dict):
        for item in value.values():
            yield from scalar_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from scalar_strings(item)
    elif isinstance(value, str):
        yield value


def test_workflow_has_expected_events():
    assert isinstance(EVENTS, dict)
    assert set(EVENTS) == {"pull_request", "push", "workflow_dispatch"}


def test_push_runs_only_on_main():
    push = EVENTS["push"]
    assert push["branches"] == ["main"]
    assert not {"branches-ignore", "tags", "tags-ignore"}.intersection(push)


def test_pull_request_target_is_forbidden():
    assert "pull_request_target" not in EVENTS


def test_workflow_token_only_reads_contents():
    assert WORKFLOW.get("permissions") == {"contents": "read"}


@pytest.mark.parametrize("job_name", tuple(JOBS))
def test_jobs_cannot_grant_write_permissions(job_name):
    permissions = JOBS[job_name].get("permissions", {})
    if isinstance(permissions, str):
        assert permissions == "read-all", f"{job_name}: запрещены права write-all"
    else:
        assert isinstance(permissions, dict)
        assert all(value in {"read", "none"} for value in permissions.values()), job_name


@pytest.mark.parametrize("job_name", tuple(JOBS))
def test_checkout_does_not_persist_credentials(job_name):
    checkouts = action_steps(job_name, "checkout")
    if job_name in CODE_JOBS:
        assert checkouts, f"{job_name}: отсутствует checkout кода"
    for step in checkouts:
        assert step.get("with", {}).get("persist-credentials") is False, job_name


def test_concurrency_groups_runs_by_ref():
    concurrency = WORKFLOW.get("concurrency", {})
    group = concurrency.get("group")
    assert isinstance(group, str) and re.search(r"\$\{\{\s*github\.ref\s*\}\}", group), (
        "concurrency.group должен разделять runs по выражению ${{ github.ref }}"
    )


def test_concurrency_cancels_stale_runs():
    assert WORKFLOW.get("concurrency", {}).get("cancel-in-progress") is True


@pytest.mark.parametrize(("earlier", "later"), tuple(pairwise(QUALITY_GATES)))
def test_quality_gates_run_in_order(earlier, later):
    names = [step.get("name") for step in JOBS["quality"]["steps"]]
    assert names.count(earlier) == 1, earlier
    assert names.count(later) == 1, later
    assert names.index(earlier) < names.index(later), f"{earlier} должен идти до {later}"


@pytest.mark.parametrize("job_name", tuple(JOBS))
def test_jobs_and_steps_do_not_ignore_failures(job_name):
    job = JOBS[job_name]
    assert job.get("continue-on-error", False) is False, job_name
    for index, step in enumerate(job["steps"], start=1):
        assert step.get("continue-on-error", False) is False, f"{job_name}: step {index}"


@pytest.mark.parametrize("job_name", tuple(JOBS))
def test_reports_are_uploaded_even_after_failure(job_name):
    uploads = action_steps(job_name, "upload-artifact")
    if job_name in CODE_JOBS:
        assert uploads, f"{job_name}: отсутствует upload отчетов"
    for step in uploads:
        assert step.get("if", "").strip() in {"always()", "${{ always() }}"}, job_name


@pytest.mark.parametrize("job_name", ("pipeline", "container"))
def test_expensive_jobs_require_quality(job_name):
    needs = JOBS[job_name].get("needs", [])
    needs = [needs] if isinstance(needs, str) else needs
    assert "quality" in needs, f"{job_name} должен зависеть от quality"


def test_container_build_tags_image_with_commit_sha():
    builds = [
        step
        for step in JOBS["container"]["steps"]
        if step.get("name") == "Build immutable image tag"
    ]
    assert len(builds) == 1, "container: нужен один step Build immutable image tag"
    # Нормализация сохраняет выражение одним аргументом; shlex отбрасывает shell-комментарии.
    command = re.sub(r"\$\{\{\s*github\.sha\s*\}\}", "${{github.sha}}", builds[0].get("run", ""))
    args = shlex.split(command, comments=True)
    assert args[:2] == ["docker", "build"], "container: step должен собирать образ docker build"
    tag = "mlops-housing-price:${{github.sha}}"
    assert any(
        arg == f"--tag={tag}" or (arg == "--tag" and args[index + 1 : index + 2] == [tag])
        for index, arg in enumerate(args)
    ), "container: --tag должен задавать mlops-housing-price:${{ github.sha }}"


@pytest.mark.parametrize("job_name", ("quality", "container"))
def test_artifact_names_include_run_id(job_name):
    uploads = action_steps(job_name, "upload-artifact")
    assert uploads, f"{job_name}: отсутствует upload отчетов"
    for step in uploads:
        name = step.get("with", {}).get("name", "")
        assert isinstance(name, str) and re.search(r"\$\{\{\s*github\.run_id\s*\}\}", name), (
            f"{job_name}: имя artifact должно содержать выражение github.run_id"
        )


@pytest.mark.parametrize("job_name", ("quality", "container"))
def test_artifacts_are_retained_for_14_days(job_name):
    uploads = action_steps(job_name, "upload-artifact")
    assert uploads, f"{job_name}: отсутствует upload отчетов"
    for step in uploads:
        assert step.get("with", {}).get("retention-days") == 14, (
            f"{job_name}: artifact должен храниться 14 дней"
        )


@pytest.mark.parametrize("path", (".github/workflows/ci.yml", "compose.yaml", "Dockerfile"))
def test_image_references_do_not_use_latest(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    if path.endswith((".yml", ".yaml")):
        values = scalar_strings(yaml.safe_load(text))
    else:
        values = (line for line in text.splitlines() if not line.lstrip().startswith("#"))
    # Runner ubuntu-latest не является тегом образа; latest-dev тоже другой тег.
    latest = re.compile(r":latest(?![A-Za-z0-9_.-])")
    assert not any(latest.search(value) for value in values), path
