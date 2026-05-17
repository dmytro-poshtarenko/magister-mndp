"""Generate Lab 12 article artefacts."""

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

from article_metadata import abstract_text, article_metadata
from bibliography import bibliography_entries, citation_keys, render_bibtex
from performance_data import generate_performance_data, summarize_performance

LAB_DIR = Path(__file__).resolve().parent
OUTPUTS = LAB_DIR / "outputs"


def save_publication_plot() -> None:
    """Save the required plot in vector and DOCX-friendly formats."""
    measurements = generate_performance_data()
    workloads = [item.workload_units for item in measurements]
    times_a = [item.algorithm_a_ms for item in measurements]
    times_b = [item.algorithm_b_ms for item in measurements]

    plt.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 11,
            "axes.labelsize": 11,
            "legend.fontsize": 10,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
        }
    )
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.plot(
        workloads,
        times_a,
        color="black",
        linestyle="-",
        marker="o",
        markersize=4,
        linewidth=1.5,
        label="Алгоритм A",
    )
    ax.plot(
        workloads,
        times_b,
        color="dimgray",
        linestyle="--",
        marker="s",
        markersize=4,
        linewidth=1.5,
        label="Алгоритм B",
    )
    ax.set_xlabel("Навантаження, кількість вхідних записів")
    ax.set_ylabel("Час виконання, ms")
    ax.grid(True, linestyle=":", linewidth=0.7, alpha=0.7)
    ax.legend(frameon=False)
    fig.tight_layout()
    for suffix in ("svg", "pdf", "png"):
        fig.savefig(
            OUTPUTS / f"lab12_time_vs_load.{suffix}",
            dpi=default_figure_dpi(),
            bbox_inches="tight",
        )
    plt.close(fig)


def write_metadata_assets() -> None:
    """Write article metadata and abstract artefacts."""
    metadata = article_metadata()
    write_csv(
        OUTPUTS / "lab12_abstract_blocks.csv",
        ("label", "text"),
        ((block.label, block.text) for block in metadata.abstract_blocks),
    )
    (OUTPUTS / "lab12_article_metadata.txt").write_text(
        "\n".join(
            [
                metadata.title,
                "; ".join(metadata.authors),
                metadata.affiliation,
                "Keywords: " + ", ".join(metadata.keywords),
                "",
                abstract_text(),
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def write_bibliography_assets() -> None:
    """Write BibTeX and citation summary artefacts."""
    (LAB_DIR / "references.bib").write_text(render_bibtex(), encoding="utf-8")
    write_csv(
        OUTPUTS / "lab12_bibliography_entries.csv",
        ("entry_type", "citation_key", "title"),
        (
            (entry.entry_type, entry.citation_key, entry.fields["title"])
            for entry in bibliography_entries()
        ),
    )
    (OUTPUTS / "lab12_citation_keys.txt").write_text(
        "\n".join(citation_keys()) + "\n",
        encoding="utf-8",
    )


def write_performance_assets() -> None:
    """Write measurement data and summary artefacts."""
    measurements = generate_performance_data()
    summary = summarize_performance(measurements)
    write_csv(
        OUTPUTS / "lab12_performance_data.csv",
        ("workload_units", "algorithm_a_ms", "algorithm_b_ms"),
        (
            (
                item.workload_units,
                f"{item.algorithm_a_ms:.3f}",
                f"{item.algorithm_b_ms:.3f}",
            )
            for item in measurements
        ),
    )
    (OUTPUTS / "lab12_performance_summary.txt").write_text(
        "\n".join(
            [
                f"First workload: {summary.first_workload}",
                f"Last workload: {summary.last_workload}",
                f"First Algorithm A time: {summary.first_time_ms:.3f} ms",
                f"Last Algorithm A time: {summary.last_time_ms:.3f} ms",
                f"Relative growth: {summary.relative_growth:.3f}",
                f"Mean advantage of Algorithm A: {summary.mean_advantage_percent:.2f}%",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    write_metadata_assets()
    write_bibliography_assets()
    write_performance_assets()
    save_publication_plot()
    for script_name in ("article_metadata.py", "bibliography.py", "performance_data.py"):
        run_command_to_text(
            [sys.executable, f"lab-12/{script_name}"],
            ROOT,
            OUTPUTS / f"lab12_{script_name.removesuffix('.py')}_demo.txt",
        )
    print("generated Lab 12 assets")


if __name__ == "__main__":
    main()
