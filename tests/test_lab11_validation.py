from __future__ import annotations

import csv
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


cross_validation = load_module("lab11_cross_validation", "lab-11/cross_validation.py")
sensitivity_analysis = load_module("lab11_sensitivity_analysis", "lab-11/sensitivity_analysis.py")
validity_threats = load_module("lab11_validity_threats", "lab-11/validity_threats.py")


def test_kfold_indices_cover_each_sample_once_as_test() -> None:
    folds = cross_validation.kfold_indices(sample_count=60, folds=5, seed=42)
    test_indices = sorted(index for _, test_index in folds for index in test_index.tolist())

    assert len(folds) == 5
    assert all(len(test_index) == 12 for _, test_index in folds)
    assert test_indices == list(range(60))


def test_kfold_validation_returns_stable_summary() -> None:
    measurements = cross_validation.generate_dataset()
    folds, summary = cross_validation.run_kfold_validation(measurements)

    assert len(measurements) == 60
    assert len(folds) == 5
    assert all(item.train_size == 48 and item.test_size == 12 for item in folds)
    assert summary.mean_mae > 0
    assert summary.std_mae <= summary.stability_threshold
    assert summary.is_stable


def test_sensitivity_analysis_identifies_more_sensitive_parameter() -> None:
    points, summary = sensitivity_analysis.run_sensitivity_analysis()

    assert len(points) == 42
    assert summary.baseline_output == 75.0
    assert summary.most_sensitive_parameter == "latency_penalty"
    assert summary.max_change_x2 > summary.max_change_x1
    assert not summary.is_brittle


def test_threats_to_validity_cover_required_categories() -> None:
    threats = validity_threats.threats_to_validity()
    categories = {item.category for item in threats}

    assert "Construct Validity" in categories
    assert "Internal Validity" in categories
    assert "External Validity" in categories
    assert all(item.threat and item.possible_impact and item.mitigation for item in threats)


def test_generated_lab11_assets_exist_and_are_non_empty() -> None:
    output_dir = ROOT / "lab-11" / "outputs"
    required_files = [
        "lab11_dataset.csv",
        "lab11_kfold_results.csv",
        "lab11_kfold_summary.txt",
        "lab11_sensitivity_results.csv",
        "lab11_sensitivity_summary.txt",
        "lab11_sensitivity_analysis.png",
        "lab11_threats_to_validity.csv",
    ]

    for file_name in required_files:
        file_path = output_dir / file_name
        assert file_path.exists()
        assert file_path.stat().st_size > 0


def test_generated_kfold_csv_has_five_folds() -> None:
    csv_path = ROOT / "lab-11" / "outputs" / "lab11_kfold_results.csv"

    with csv_path.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 5
    assert rows[0]["train_size"] == "48"
    assert rows[0]["test_size"] == "12"
