"""Effect size calculations for Lab 9."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class EffectSizeResult:
    """Cohen's d and supporting statistics."""

    mean_a: float
    mean_b: float
    std_a: float
    std_b: float
    pooled_sd: float
    cohens_d: float
    magnitude: str


def pooled_standard_deviation(group_a: np.ndarray, group_b: np.ndarray) -> float:
    """Return pooled standard deviation for two independent samples."""
    var_a = np.var(group_a, ddof=1)
    var_b = np.var(group_b, ddof=1)
    numerator = (len(group_a) - 1) * var_a + (len(group_b) - 1) * var_b
    denominator = len(group_a) + len(group_b) - 2
    return float(np.sqrt(numerator / denominator))


def interpret_cohens_d(value: float) -> str:
    """Return a conventional practical interpretation of Cohen's d."""
    absolute = abs(value)
    if absolute < 0.2:
        return "negligible"
    if absolute < 0.5:
        return "small"
    if absolute < 0.8:
        return "medium"
    return "large"


def cohens_d_result(group_a: np.ndarray, group_b: np.ndarray) -> EffectSizeResult:
    """Calculate Cohen's d for Group A minus Group B."""
    mean_a = float(np.mean(group_a))
    mean_b = float(np.mean(group_b))
    std_a = float(np.std(group_a, ddof=1))
    std_b = float(np.std(group_b, ddof=1))
    pooled_sd = pooled_standard_deviation(group_a, group_b)
    cohens_d = (mean_a - mean_b) / pooled_sd
    return EffectSizeResult(
        mean_a=mean_a,
        mean_b=mean_b,
        std_a=std_a,
        std_b=std_b,
        pooled_sd=pooled_sd,
        cohens_d=float(cohens_d),
        magnitude=interpret_cohens_d(float(cohens_d)),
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
    result = cohens_d_result(
        values_by_group(cleaned, GROUP_A),
        values_by_group(cleaned, GROUP_B),
    )
    print(f"Mean A: {result.mean_a:.3f}")
    print(f"Mean B: {result.mean_b:.3f}")
    print(f"Pooled SD: {result.pooled_sd:.3f}")
    print(f"Cohen's d: {result.cohens_d:.3f}")
    print(f"Magnitude: {result.magnitude}")


if __name__ == "__main__":
    main()
