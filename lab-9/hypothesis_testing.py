"""Hypothesis testing utilities for Lab 9."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class NormalityResult:
    """Shapiro-Wilk normality result for one group."""

    group: str
    statistic: float
    p_value: float
    is_normal: bool


@dataclass(frozen=True)
class HypothesisTestResult:
    """Selected statistical test result."""

    test_name: str
    statistic: float
    p_value: float
    alpha: float
    reject_h0: bool
    interpretation: str


def shapiro_result(values: np.ndarray, group: str, alpha: float = 0.05) -> NormalityResult:
    """Run Shapiro-Wilk normality test."""
    statistic, p_value = stats.shapiro(values)
    return NormalityResult(
        group=group,
        statistic=float(statistic),
        p_value=float(p_value),
        is_normal=bool(p_value > alpha),
    )


def select_and_run_test(
    group_a: np.ndarray,
    group_b: np.ndarray,
    *,
    alpha: float = 0.05,
) -> tuple[list[NormalityResult], HypothesisTestResult]:
    """Select t-test for normal data, otherwise Mann-Whitney U."""
    normality = [
        shapiro_result(group_a, "Group A", alpha),
        shapiro_result(group_b, "Group B", alpha),
    ]
    if all(result.is_normal for result in normality):
        statistic, p_value = stats.ttest_ind(group_a, group_b, equal_var=False)
        test_name = "Welch independent t-test"
    else:
        statistic, p_value = stats.mannwhitneyu(group_a, group_b, alternative="two-sided")
        test_name = "Mann-Whitney U"

    reject_h0 = bool(p_value < alpha)
    if reject_h0:
        interpretation = (
            "The null hypothesis is rejected: the observed difference is statistically "
            "significant at alpha = 0.05."
        )
    else:
        interpretation = (
            "The null hypothesis is not rejected: there is not enough evidence of a "
            "statistically significant difference at alpha = 0.05."
        )
    return normality, HypothesisTestResult(
        test_name=test_name,
        statistic=float(statistic),
        p_value=float(p_value),
        alpha=alpha,
        reject_h0=reject_h0,
        interpretation=interpretation,
    )


def main() -> None:
    from data_cleaning import (
        GROUP_A,
        GROUP_B,
        clean_dataset,
        generate_dirty_dataset,
        values_by_group,
    )

    cleaned, _summary = clean_dataset(generate_dirty_dataset())
    group_a = values_by_group(cleaned, GROUP_A)
    group_b = values_by_group(cleaned, GROUP_B)
    normality, result = select_and_run_test(group_a, group_b)
    for item in normality:
        print(f"{item.group}: Shapiro p={item.p_value:.6f}; normal={item.is_normal}")
    print(f"Test: {result.test_name}")
    print(f"Statistic: {result.statistic:.6f}")
    print(f"p-value: {result.p_value:.6f}")
    print(result.interpretation)


if __name__ == "__main__":
    main()
