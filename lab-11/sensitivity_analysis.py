"""Sensitivity analysis model for Lab 11."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SensitivityPoint:
    """One model output under a parameter perturbation."""

    parameter: str
    percentage: float
    parameter_value: float
    output_value: float
    relative_output_change: float


@dataclass(frozen=True)
class SensitivitySummary:
    """Aggregated sensitivity interpretation."""

    baseline_output: float
    max_change_x1: float
    max_change_x2: float
    most_sensitive_parameter: str
    is_brittle: bool
    interpretation: str


def research_model(throughput_factor: float, latency_penalty: float) -> float:
    """Model output used as a simplified research result."""
    return 10.0 * throughput_factor + latency_penalty**2


def run_sensitivity_analysis(
    base_x1: float = 5.0,
    base_x2: float = 5.0,
    points: int = 21,
    brittle_threshold: float = 0.50,
) -> tuple[list[SensitivityPoint], SensitivitySummary]:
    """Vary one parameter at a time from 80% to 120% of its baseline value."""
    baseline = research_model(base_x1, base_x2)
    percentages = np.linspace(80.0, 120.0, points)
    results: list[SensitivityPoint] = []

    for percentage in percentages:
        multiplier = percentage / 100.0
        x1_value = base_x1 * multiplier
        y_x1 = research_model(x1_value, base_x2)
        results.append(
            SensitivityPoint(
                parameter="throughput_factor",
                percentage=float(percentage),
                parameter_value=float(x1_value),
                output_value=float(y_x1),
                relative_output_change=float((y_x1 - baseline) / baseline),
            )
        )

        x2_value = base_x2 * multiplier
        y_x2 = research_model(base_x1, x2_value)
        results.append(
            SensitivityPoint(
                parameter="latency_penalty",
                percentage=float(percentage),
                parameter_value=float(x2_value),
                output_value=float(y_x2),
                relative_output_change=float((y_x2 - baseline) / baseline),
            )
        )

    x1_changes = [
        abs(item.relative_output_change)
        for item in results
        if item.parameter == "throughput_factor"
    ]
    x2_changes = [
        abs(item.relative_output_change)
        for item in results
        if item.parameter == "latency_penalty"
    ]
    max_x1 = max(x1_changes)
    max_x2 = max(x2_changes)
    most_sensitive = "latency_penalty" if max_x2 > max_x1 else "throughput_factor"
    is_brittle = max(max_x1, max_x2) >= brittle_threshold
    interpretation = (
        "Model output is more sensitive to latency_penalty because this parameter has "
        "a quadratic contribution."
        if most_sensitive == "latency_penalty"
        else "Model output is more sensitive to throughput_factor."
    )

    summary = SensitivitySummary(
        baseline_output=float(baseline),
        max_change_x1=float(max_x1),
        max_change_x2=float(max_x2),
        most_sensitive_parameter=most_sensitive,
        is_brittle=is_brittle,
        interpretation=interpretation,
    )
    return results, summary


def main() -> None:
    _, summary = run_sensitivity_analysis()
    print(f"Baseline output: {summary.baseline_output:.3f}")
    print(f"Max throughput_factor change: {summary.max_change_x1:.3f}")
    print(f"Max latency_penalty change: {summary.max_change_x2:.3f}")
    print(f"Most sensitive parameter: {summary.most_sensitive_parameter}")
    print(f"Brittle: {summary.is_brittle}")


if __name__ == "__main__":
    main()
