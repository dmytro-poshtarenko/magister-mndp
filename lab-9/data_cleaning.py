"""Dirty dataset generation and IQR-based cleaning for Lab 9."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

GROUP_A = "Group A (baseline)"
GROUP_B = "Group B (optimized)"


@dataclass(frozen=True)
class CleaningSummary:
    """Summary of data cleaning actions."""

    original_rows: int
    missing_values_before: int
    missing_values_after: int
    imputed_values: int
    outliers_removed: int
    cleaned_rows: int


def generate_dirty_dataset(seed: int = 42, sample_size: int = 50) -> pd.DataFrame:
    """Generate compilation-time measurements with NaN values and outliers."""
    rng = np.random.default_rng(seed)
    group_a = rng.normal(loc=100.0, scale=10.0, size=sample_size)
    group_b = rng.normal(loc=92.0, scale=12.0, size=sample_size)

    rows = [
        {"group": GROUP_A, "compile_time_ms": value}
        for value in group_a
    ] + [
        {"group": GROUP_B, "compile_time_ms": value}
        for value in group_b
    ]
    frame = pd.DataFrame(rows)

    dirty_rows = pd.DataFrame(
        [
            {"group": GROUP_A, "compile_time_ms": np.nan},
            {"group": GROUP_B, "compile_time_ms": np.nan},
            {"group": GROUP_A, "compile_time_ms": -5.0},
            {"group": GROUP_B, "compile_time_ms": 10_000.0},
        ]
    )
    return pd.concat([frame, dirty_rows], ignore_index=True)


def impute_missing_with_group_median(data: pd.DataFrame) -> pd.DataFrame:
    """Fill missing values with the median of the corresponding group."""
    result = data.copy()
    result["compile_time_ms"] = result.groupby("group")["compile_time_ms"].transform(
        lambda series: series.fillna(series.median())
    )
    return result


def iqr_bounds(values: pd.Series) -> tuple[float, float]:
    """Return lower and upper IQR outlier bounds."""
    q1 = float(values.quantile(0.25))
    q3 = float(values.quantile(0.75))
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr


def remove_iqr_outliers(data: pd.DataFrame) -> pd.DataFrame:
    """Remove IQR outliers independently for each group."""
    cleaned_groups: list[pd.DataFrame] = []
    for _group, group_frame in data.groupby("group", sort=False):
        lower, upper = iqr_bounds(group_frame["compile_time_ms"])
        mask = group_frame["compile_time_ms"].between(lower, upper, inclusive="both")
        cleaned_groups.append(group_frame.loc[mask])
    return pd.concat(cleaned_groups, ignore_index=True)


def clean_dataset(data: pd.DataFrame) -> tuple[pd.DataFrame, CleaningSummary]:
    """Impute missing values and remove IQR outliers."""
    missing_before = int(data["compile_time_ms"].isna().sum())
    imputed = impute_missing_with_group_median(data)
    cleaned = remove_iqr_outliers(imputed)
    summary = CleaningSummary(
        original_rows=len(data),
        missing_values_before=missing_before,
        missing_values_after=int(imputed["compile_time_ms"].isna().sum()),
        imputed_values=missing_before,
        outliers_removed=len(imputed) - len(cleaned),
        cleaned_rows=len(cleaned),
    )
    return cleaned, summary


def values_by_group(data: pd.DataFrame, group: str) -> np.ndarray:
    """Return numeric values for one group."""
    return data.loc[data["group"] == group, "compile_time_ms"].to_numpy(dtype=float)


def main() -> None:
    dirty = generate_dirty_dataset()
    cleaned, summary = clean_dataset(dirty)
    print(f"original rows: {summary.original_rows}")
    print(f"missing before: {summary.missing_values_before}")
    print(f"missing after: {summary.missing_values_after}")
    print(f"outliers removed: {summary.outliers_removed}")
    print(f"cleaned rows: {summary.cleaned_rows}")
    print(f"Group A mean after cleaning: {values_by_group(cleaned, GROUP_A).mean():.3f}")
    print(f"Group B mean after cleaning: {values_by_group(cleaned, GROUP_B).mean():.3f}")


if __name__ == "__main__":
    main()
