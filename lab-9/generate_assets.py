"""Generate required Lab 9 report artefacts."""

from __future__ import annotations

# ruff: noqa: E402, I001

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.figures import activate_headless_matplotlib_backend, default_figure_dpi
from tools.report_assets import write_csv

activate_headless_matplotlib_backend()

import matplotlib.pyplot as plt

from data_cleaning import GROUP_A, GROUP_B, clean_dataset, generate_dirty_dataset, values_by_group
from effect_size import cohens_d_result
from hypothesis_testing import select_and_run_test

OUTPUTS = Path(__file__).resolve().parent / "outputs"


def run_command_to_text(command: list[str], output_path: Path) -> None:
    """Run a command from the repository root and store its output."""
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
    output_path.write_text(
        "$ " + " ".join(command) + "\n" + completed.stdout + completed.stderr,
        encoding="utf-8",
    )


def save_boxplot(data, path: Path, title: str) -> Path:
    """Save a two-group boxplot."""
    fig, ax = plt.subplots(figsize=(8, 5))
    group_a = data.loc[data["group"] == GROUP_A, "compile_time_ms"].dropna().to_numpy(dtype=float)
    group_b = data.loc[data["group"] == GROUP_B, "compile_time_ms"].dropna().to_numpy(dtype=float)
    ax.boxplot(
        [group_a, group_b],
        tick_labels=["Group A\nbaseline", "Group B\noptimized"],
        patch_artist=True,
        boxprops={"facecolor": "#d6eaf8", "color": "#1f618d"},
        medianprops={"color": "#922b21", "linewidth": 2},
    )
    if min(group_a.min(), group_b.min()) <= 0 or max(group_a.max(), group_b.max()) > 1_000:
        ax.set_yscale("symlog", linthresh=100)
        ax.text(
            0.02,
            0.96,
            "Symlog scale keeps negative and extreme outliers visible.",
            transform=ax.transAxes,
            va="top",
            fontsize=8,
            color="#555555",
        )
    ax.set_title(title)
    ax.set_ylabel("Compilation time, ms")
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    dirty = generate_dirty_dataset()
    cleaned, cleaning_summary = clean_dataset(dirty)
    group_a = values_by_group(cleaned, GROUP_A)
    group_b = values_by_group(cleaned, GROUP_B)
    normality, hypothesis = select_and_run_test(group_a, group_b)
    effect = cohens_d_result(group_a, group_b)

    dirty.to_csv(OUTPUTS / "lab9_dirty_dataset.csv", index=False)
    cleaned.to_csv(OUTPUTS / "lab9_cleaned_dataset.csv", index=False)
    save_boxplot(dirty, OUTPUTS / "lab9_boxplot_before.png", "Boxplot before cleaning")
    save_boxplot(cleaned, OUTPUTS / "lab9_boxplot_after.png", "Boxplot after cleaning")

    write_csv(
        OUTPUTS / "lab9_cleaning_summary.csv",
        (
            "original_rows",
            "missing_values_before",
            "missing_values_after",
            "imputed_values",
            "outliers_removed",
            "cleaned_rows",
        ),
        (
            (
                cleaning_summary.original_rows,
                cleaning_summary.missing_values_before,
                cleaning_summary.missing_values_after,
                cleaning_summary.imputed_values,
                cleaning_summary.outliers_removed,
                cleaning_summary.cleaned_rows,
            ),
        ),
    )
    write_csv(
        OUTPUTS / "lab9_normality.csv",
        ("group", "statistic", "p_value", "is_normal"),
        (
            (
                item.group,
                f"{item.statistic:.6f}",
                f"{item.p_value:.6f}",
                item.is_normal,
            )
            for item in normality
        ),
    )
    write_csv(
        OUTPUTS / "lab9_hypothesis_test.csv",
        ("test_name", "statistic", "p_value", "alpha", "reject_h0", "interpretation"),
        (
            (
                hypothesis.test_name,
                f"{hypothesis.statistic:.6f}",
                f"{hypothesis.p_value:.6f}",
                hypothesis.alpha,
                hypothesis.reject_h0,
                hypothesis.interpretation,
            ),
        ),
    )
    write_csv(
        OUTPUTS / "lab9_effect_size.csv",
        ("mean_a", "mean_b", "std_a", "std_b", "pooled_sd", "cohens_d", "magnitude"),
        (
            (
                f"{effect.mean_a:.6f}",
                f"{effect.mean_b:.6f}",
                f"{effect.std_a:.6f}",
                f"{effect.std_b:.6f}",
                f"{effect.pooled_sd:.6f}",
                f"{effect.cohens_d:.6f}",
                effect.magnitude,
            ),
        ),
    )

    summary = "\n".join(
        [
            f"Original rows: {cleaning_summary.original_rows}",
            f"Missing values before: {cleaning_summary.missing_values_before}",
            f"Missing values after: {cleaning_summary.missing_values_after}",
            f"Outliers removed: {cleaning_summary.outliers_removed}",
            f"Cleaned rows: {cleaning_summary.cleaned_rows}",
            f"Selected test: {hypothesis.test_name}",
            f"Test p-value: {hypothesis.p_value:.6f}",
            f"Reject H0: {hypothesis.reject_h0}",
            f"Cohen's d: {effect.cohens_d:.6f}",
            f"Effect magnitude: {effect.magnitude}",
        ]
    )
    (OUTPUTS / "lab9_summary.txt").write_text(summary + "\n", encoding="utf-8")
    run_command_to_text(
        [sys.executable, "lab-9/data_cleaning.py"],
        OUTPUTS / "lab9_data_cleaning_demo.txt",
    )
    run_command_to_text(
        [sys.executable, "lab-9/hypothesis_testing.py"],
        OUTPUTS / "lab9_hypothesis_demo.txt",
    )
    run_command_to_text(
        [sys.executable, "lab-9/effect_size.py"],
        OUTPUTS / "lab9_effect_size_demo.txt",
    )

    print("generated Lab 9 assets")


if __name__ == "__main__":
    main()
