"""Smoke training из CI (ЛР8): params.smoke.yaml обучает модель на образце без полного набора."""

import shutil
from pathlib import Path

import yaml

from housing_price import train, validate_data
from housing_price.train import load_bundle

ROOT = Path(__file__).resolve().parents[2]


def test_smoke_params_differ_from_pipeline_only_where_documented():
    pipeline = yaml.safe_load((ROOT / "params.yaml").read_text(encoding="utf-8"))
    smoke = yaml.safe_load((ROOT / "params.smoke.yaml").read_text(encoding="utf-8"))

    assert smoke["data"]["raw"] == "data/housing_sample.csv"
    assert smoke["train"]["model"] == pipeline["train"]["model"]
    assert smoke["train"]["seed"] == pipeline["train"]["seed"]
    assert smoke["preprocess"] == pipeline["preprocess"]
    assert set(smoke) == set(pipeline)


def test_smoke_training_on_sample_produces_loadable_bundle(tmp_path, monkeypatch):
    for name in ("params.smoke.yaml", "data/housing_sample.csv", "data/contract.json"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, tmp_path / name)
    monkeypatch.chdir(tmp_path)
    report = Path("reports/validation/ci.json")

    assert (
        validate_data.main(
            [
                "--data",
                "data/housing_sample.csv",
                "--contract",
                "data/contract.json",
                "--report",
                str(report),
            ]
        )
        == 0
    )
    assert train.main(["--params", "params.smoke.yaml", "--validation-report", str(report)]) == 0

    bundle = load_bundle(tmp_path / "models" / "model.joblib")
    assert bundle["train"]["rf_n_estimators"] == 10


def test_smoke_training_refuses_report_of_other_data(tmp_path, monkeypatch):
    for name in ("params.smoke.yaml", "data/housing_sample.csv"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, tmp_path / name)
    monkeypatch.chdir(tmp_path)

    missing = "reports/validation/absent.json"
    assert train.main(["--params", "params.smoke.yaml", "--validation-report", missing]) == 2
    assert not Path("models/model.joblib").exists()
