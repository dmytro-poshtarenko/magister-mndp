from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


data_cleaning = load_module("lab9_data_cleaning", "lab-9/data_cleaning.py")
hypothesis = load_module("lab9_hypothesis_testing", "lab-9/hypothesis_testing.py")
effect_size = load_module("lab9_effect_size", "lab-9/effect_size.py")


def test_cleaning_imputes_missing_values_and_removes_outliers() -> None:
    dirty = data_cleaning.generate_dirty_dataset()
    cleaned, summary = data_cleaning.clean_dataset(dirty)

    assert summary.original_rows == 104
    assert summary.missing_values_before == 2
    assert summary.missing_values_after == 0
    assert summary.imputed_values == 2
    assert summary.outliers_removed == 2
    assert len(cleaned) == summary.cleaned_rows
    assert not cleaned["compile_time_ms"].isna().any()
    assert cleaned["compile_time_ms"].min() > 0
    assert cleaned["compile_time_ms"].max() < 200


def test_iqr_bounds_detect_known_outliers() -> None:
    dirty = data_cleaning.generate_dirty_dataset()
    imputed = data_cleaning.impute_missing_with_group_median(dirty)
    cleaned = data_cleaning.remove_iqr_outliers(imputed)

    assert -5.0 not in set(cleaned["compile_time_ms"])
    assert 10_000.0 not in set(cleaned["compile_time_ms"])


def test_hypothesis_testing_selects_t_test_for_cleaned_data() -> None:
    dirty = data_cleaning.generate_dirty_dataset()
    cleaned, _summary = data_cleaning.clean_dataset(dirty)
    group_a = data_cleaning.values_by_group(cleaned, data_cleaning.GROUP_A)
    group_b = data_cleaning.values_by_group(cleaned, data_cleaning.GROUP_B)

    normality, result = hypothesis.select_and_run_test(group_a, group_b)

    assert all(item.is_normal for item in normality)
    assert result.test_name == "Welch independent t-test"
    assert result.p_value < 0.05
    assert result.reject_h0


def test_hypothesis_testing_falls_back_to_mann_whitney_for_non_normal_data() -> None:
    group_a = np.array([1, 1, 1, 1, 1, 2, 20, 30], dtype=float)
    group_b = np.array([1, 2, 2, 2, 3, 3, 4, 5], dtype=float)

    _normality, result = hypothesis.select_and_run_test(group_a, group_b)

    assert result.test_name == "Mann-Whitney U"


def test_cohens_d_result_reports_large_effect() -> None:
    dirty = data_cleaning.generate_dirty_dataset()
    cleaned, _summary = data_cleaning.clean_dataset(dirty)
    group_a = data_cleaning.values_by_group(cleaned, data_cleaning.GROUP_A)
    group_b = data_cleaning.values_by_group(cleaned, data_cleaning.GROUP_B)

    result = effect_size.cohens_d_result(group_a, group_b)

    assert result.pooled_sd > 0
    assert result.cohens_d > 0.8
    assert result.magnitude == "large"
