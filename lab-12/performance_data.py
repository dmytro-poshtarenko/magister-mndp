"""Reproducible performance data for Lab 12 publication plot."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PerformanceMeasurement:
    """One workload and execution time measurement."""

    workload_units: int
    algorithm_a_ms: float
    algorithm_b_ms: float


@dataclass(frozen=True)
class PerformanceSummary:
    """Summary values used in the article draft."""

    first_workload: int
    last_workload: int
    first_time_ms: float
    last_time_ms: float
    relative_growth: float
    mean_advantage_percent: float


def generate_performance_data(seed: int = 2026) -> list[PerformanceMeasurement]:
    """Generate deterministic execution time data under increasing workload."""
    rng = np.random.default_rng(seed)
    workloads = np.arange(100, 1100, 100)
    noise_a = rng.normal(0.0, 2.0, size=len(workloads))
    noise_b = rng.normal(0.0, 2.3, size=len(workloads))
    algorithm_a = 8.0 + 0.215 * workloads + noise_a
    algorithm_b = 14.0 + 0.255 * workloads + noise_b
    return [
        PerformanceMeasurement(
            workload_units=int(workload),
            algorithm_a_ms=round(float(time_a), 3),
            algorithm_b_ms=round(float(time_b), 3),
        )
        for workload, time_a, time_b in zip(
            workloads,
            algorithm_a,
            algorithm_b,
            strict=True,
        )
    ]


def summarize_performance(
    measurements: list[PerformanceMeasurement],
) -> PerformanceSummary:
    """Return summary statistics for the article text."""
    if not measurements:
        raise ValueError("measurements must not be empty")
    first = measurements[0]
    last = measurements[-1]
    advantages = [
        (item.algorithm_b_ms - item.algorithm_a_ms) / item.algorithm_b_ms * 100.0
        for item in measurements
    ]
    return PerformanceSummary(
        first_workload=first.workload_units,
        last_workload=last.workload_units,
        first_time_ms=first.algorithm_a_ms,
        last_time_ms=last.algorithm_a_ms,
        relative_growth=last.algorithm_a_ms / first.algorithm_a_ms,
        mean_advantage_percent=float(np.mean(advantages)),
    )


def main() -> None:
    measurements = generate_performance_data()
    summary = summarize_performance(measurements)
    print(f"Measurements: {len(measurements)}")
    print(f"Algorithm A first time: {summary.first_time_ms:.3f} ms")
    print(f"Algorithm A last time: {summary.last_time_ms:.3f} ms")
    print(f"Mean advantage: {summary.mean_advantage_percent:.2f}%")


if __name__ == "__main__":
    main()
