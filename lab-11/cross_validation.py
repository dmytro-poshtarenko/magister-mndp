"""K-Fold cross-validation utilities for Lab 11."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class AlgorithmMeasurement:
    """One synthetic algorithm timing measurement."""

    sample_id: int
    input_size: int
    execution_time_ms: float


@dataclass(frozen=True)
class FoldResult:
    """Validation result for one fold."""

    fold: int
    train_size: int
    test_size: int
    slope: float
    intercept: float
    mae: float
    rmse: float


@dataclass(frozen=True)
class CrossValidationSummary:
    """Aggregated validation metrics."""

    mean_mae: float
    std_mae: float
    mean_rmse: float
    std_rmse: float
    stability_threshold: float
    is_stable: bool


def generate_dataset(sample_count: int = 60, seed: int = 42) -> list[AlgorithmMeasurement]:
    """Generate reproducible algorithm execution time measurements."""
    rng = np.random.default_rng(seed)
    input_sizes = np.linspace(200, 6000, sample_count, dtype=int)
    noise = rng.normal(loc=0.0, scale=18.0, size=sample_count)
    execution_times = 25.0 + 0.035 * input_sizes + noise
    return [
        AlgorithmMeasurement(
            sample_id=index + 1,
            input_size=int(size),
            execution_time_ms=round(float(max(time_ms, 1.0)), 3),
        )
        for index, (size, time_ms) in enumerate(zip(input_sizes, execution_times, strict=True))
    ]


def dataset_arrays(
    measurements: list[AlgorithmMeasurement],
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Convert measurements to feature and target arrays."""
    x = np.array([item.input_size for item in measurements], dtype=float)
    y = np.array([item.execution_time_ms for item in measurements], dtype=float)
    return x, y


def kfold_indices(
    sample_count: int,
    folds: int = 5,
    seed: int = 42,
) -> list[tuple[NDArray[np.int64], NDArray[np.int64]]]:
    """Return shuffled train/test indices for K-Fold validation."""
    if folds < 2:
        raise ValueError("folds must be at least 2")
    if sample_count < folds:
        raise ValueError("sample_count must be greater than or equal to folds")

    rng = np.random.default_rng(seed)
    indices = rng.permutation(sample_count)
    fold_sizes = np.full(folds, sample_count // folds, dtype=int)
    fold_sizes[: sample_count % folds] += 1

    result: list[tuple[NDArray[np.int64], NDArray[np.int64]]] = []
    start = 0
    for fold_size in fold_sizes:
        stop = start + int(fold_size)
        test_index = indices[start:stop]
        train_index = np.concatenate((indices[:start], indices[stop:]))
        result.append((train_index, test_index))
        start = stop
    return result


def fit_linear_model(
    x_train: NDArray[np.float64],
    y_train: NDArray[np.float64],
) -> tuple[float, float]:
    """Fit y = slope * x + intercept by least squares."""
    slope, intercept = np.polyfit(x_train, y_train, deg=1)
    return float(slope), float(intercept)


def predict(x: NDArray[np.float64], slope: float, intercept: float) -> NDArray[np.float64]:
    """Return linear model predictions."""
    return slope * x + intercept


def run_kfold_validation(
    measurements: list[AlgorithmMeasurement],
    folds: int = 5,
    seed: int = 42,
    stability_threshold: float = 4.0,
) -> tuple[list[FoldResult], CrossValidationSummary]:
    """Run K-Fold validation and return fold metrics plus summary."""
    x, y = dataset_arrays(measurements)
    fold_results: list[FoldResult] = []
    for fold, (train_index, test_index) in enumerate(
        kfold_indices(len(measurements), folds=folds, seed=seed),
        start=1,
    ):
        slope, intercept = fit_linear_model(x[train_index], y[train_index])
        y_pred = predict(x[test_index], slope, intercept)
        errors = y_pred - y[test_index]
        mae = float(np.mean(np.abs(errors)))
        rmse = float(np.sqrt(np.mean(errors**2)))
        fold_results.append(
            FoldResult(
                fold=fold,
                train_size=len(train_index),
                test_size=len(test_index),
                slope=slope,
                intercept=intercept,
                mae=mae,
                rmse=rmse,
            )
        )

    mae_values = np.array([item.mae for item in fold_results], dtype=float)
    rmse_values = np.array([item.rmse for item in fold_results], dtype=float)
    summary = CrossValidationSummary(
        mean_mae=float(np.mean(mae_values)),
        std_mae=float(np.std(mae_values, ddof=0)),
        mean_rmse=float(np.mean(rmse_values)),
        std_rmse=float(np.std(rmse_values, ddof=0)),
        stability_threshold=stability_threshold,
        is_stable=bool(float(np.std(mae_values, ddof=0)) <= stability_threshold),
    )
    return fold_results, summary


def main() -> None:
    measurements = generate_dataset()
    folds, summary = run_kfold_validation(measurements)
    for item in folds:
        print(f"Fold {item.fold}: MAE={item.mae:.3f}, RMSE={item.rmse:.3f}")
    print(f"Mean MAE: {summary.mean_mae:.3f}")
    print(f"Std MAE: {summary.std_mae:.3f}")
    print(f"Stable: {summary.is_stable}")


if __name__ == "__main__":
    main()
