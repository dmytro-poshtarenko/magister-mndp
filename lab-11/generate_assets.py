"""Generate required Lab 11 report artefacts."""

from __future__ import annotations

# ruff: noqa: E402, I001

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.figures import activate_headless_matplotlib_backend, default_figure_dpi
from tools.report_assets import run_command_to_text, write_csv

activate_headless_matplotlib_backend()

import matplotlib.pyplot as plt

from cross_validation import generate_dataset, run_kfold_validation
from sensitivity_analysis import run_sensitivity_analysis
from validity_threats import SCENARIO, threats_to_validity

OUTPUTS = Path(__file__).resolve().parent / "outputs"


def save_sensitivity_plot() -> Path:
    """Save the required sensitivity analysis plot."""
    points, summary = run_sensitivity_analysis()
    path = OUTPUTS / "lab11_sensitivity_analysis.png"
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for parameter, label, marker in (
        ("throughput_factor", "Sensitivity to throughput factor", "o"),
        ("latency_penalty", "Sensitivity to latency penalty", "x"),
    ):
        subset = [item for item in points if item.parameter == parameter]
        ax.plot(
            [item.percentage for item in subset],
            [item.output_value for item in subset],
            marker=marker,
            linewidth=1.8,
            label=label,
        )
    ax.axvline(100, color="#666666", linestyle="--", linewidth=1)
    ax.axhline(summary.baseline_output, color="#999999", linestyle=":", linewidth=1)
    ax.set_title("Sensitivity Analysis: Output Under Input Variation")
    ax.set_xlabel("Input parameter value, % of baseline")
    ax.set_ylabel("Model output Y")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def write_cross_validation_assets() -> None:
    """Write K-Fold dataset, fold metrics, and textual summary."""
    measurements = generate_dataset()
    folds, summary = run_kfold_validation(measurements)
    write_csv(
        OUTPUTS / "lab11_dataset.csv",
        ("sample_id", "input_size", "execution_time_ms"),
        (
            (item.sample_id, item.input_size, f"{item.execution_time_ms:.3f}")
            for item in measurements
        ),
    )
    write_csv(
        OUTPUTS / "lab11_kfold_results.csv",
        ("fold", "train_size", "test_size", "slope", "intercept", "mae", "rmse"),
        (
            (
                item.fold,
                item.train_size,
                item.test_size,
                f"{item.slope:.6f}",
                f"{item.intercept:.3f}",
                f"{item.mae:.3f}",
                f"{item.rmse:.3f}",
            )
            for item in folds
        ),
    )
    conclusion = (
        "stable"
        if summary.is_stable
        else "unstable"
    )
    (OUTPUTS / "lab11_kfold_summary.txt").write_text(
        "\n".join(
            [
                f"Mean MAE: {summary.mean_mae:.3f}",
                f"Std MAE: {summary.std_mae:.3f}",
                f"Mean RMSE: {summary.mean_rmse:.3f}",
                f"Std RMSE: {summary.std_rmse:.3f}",
                f"Stability threshold: {summary.stability_threshold:.3f}",
                f"Conclusion: results are {conclusion}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def write_sensitivity_assets() -> None:
    """Write sensitivity points, summary, and required graph."""
    points, summary = run_sensitivity_analysis()
    write_csv(
        OUTPUTS / "lab11_sensitivity_results.csv",
        (
            "parameter",
            "percentage",
            "parameter_value",
            "output_value",
            "relative_output_change",
        ),
        (
            (
                item.parameter,
                f"{item.percentage:.1f}",
                f"{item.parameter_value:.3f}",
                f"{item.output_value:.3f}",
                f"{item.relative_output_change:.4f}",
            )
            for item in points
        ),
    )
    (OUTPUTS / "lab11_sensitivity_summary.txt").write_text(
        "\n".join(
            [
                f"Baseline output: {summary.baseline_output:.3f}",
                f"Max throughput_factor change: {summary.max_change_x1:.4f}",
                f"Max latency_penalty change: {summary.max_change_x2:.4f}",
                f"Most sensitive parameter: {summary.most_sensitive_parameter}",
                f"Brittle: {summary.is_brittle}",
                summary.interpretation,
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    save_sensitivity_plot()


def write_threats_assets() -> None:
    """Write threats to validity table and scenario note."""
    threats = threats_to_validity()
    write_csv(
        OUTPUTS / "lab11_threats_to_validity.csv",
        ("category", "threat", "possible_impact", "mitigation"),
        (
            (item.category, item.threat, item.possible_impact, item.mitigation)
            for item in threats
        ),
    )
    (OUTPUTS / "lab11_threats_summary.txt").write_text(
        SCENARIO + "\n\n" + "\n".join(f"{item.category}: {item.threat}" for item in threats) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    write_cross_validation_assets()
    write_sensitivity_assets()
    write_threats_assets()
    run_command_to_text(
        [sys.executable, "lab-11/cross_validation.py"],
        ROOT,
        OUTPUTS / "lab11_cross_validation_demo.txt",
    )
    run_command_to_text(
        [sys.executable, "lab-11/sensitivity_analysis.py"],
        ROOT,
        OUTPUTS / "lab11_sensitivity_demo.txt",
    )
    run_command_to_text(
        [sys.executable, "lab-11/validity_threats.py"],
        ROOT,
        OUTPUTS / "lab11_threats_demo.txt",
    )
    print("generated Lab 11 assets")


if __name__ == "__main__":
    main()
