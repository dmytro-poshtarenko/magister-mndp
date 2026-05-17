"""Generate required Lab 5 report artefacts."""

# ruff: noqa: E402, I001

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.figures import activate_headless_matplotlib_backend, default_figure_dpi
from tools.report_assets import write_csv

activate_headless_matplotlib_backend()

import matplotlib.patches as patches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

from adapter_pattern import analogy_mapping, demo_adapter  # noqa: E402
from genetic_password import DEFAULT_TARGET, GeneticRunResult, run_mutation_experiment  # noqa: E402
from monte_carlo_pi import run_pi_experiment  # noqa: E402

OUTPUTS = Path(__file__).resolve().parent / "outputs"


def save_fitness_plot(results: list[GeneticRunResult]) -> Path:
    """Save the required fitness-over-generations chart."""
    path = OUTPUTS / "lab5_fitness_history.png"
    fig, ax = plt.subplots(figsize=(9, 5))
    for result in results:
        x_values = range(1, len(result.fitness_history) + 1)
        label = f"mutation {result.mutation_rate:.2f}"
        ax.plot(x_values, result.fitness_history, linewidth=2, label=label)
    ax.set_title("Genetic algorithm fitness history")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Best fitness")
    ax.set_ylim(0, len(DEFAULT_TARGET) + 0.5)
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def draw_class_box(
    ax: plt.Axes,
    xy: tuple[float, float],
    width: float,
    height: float,
    title: str,
    members: list[str],
    color: str,
) -> None:
    """Draw a compact UML-like class box."""
    x, y = xy
    box = patches.FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.04",
        linewidth=1.4,
        edgecolor="#1f2d3d",
        facecolor=color,
    )
    ax.add_patch(box)
    ax.plot([x, x + width], [y + height - 0.55, y + height - 0.55], color="#1f2d3d", lw=1)
    ax.text(x + width / 2, y + height - 0.28, title, ha="center", va="center", weight="bold")
    ax.text(x + 0.18, y + height - 0.85, "\n".join(members), ha="left", va="top", fontsize=9)


def arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float], label: str) -> None:
    """Draw a labeled relation arrow."""
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops={"arrowstyle": "->", "lw": 1.4, "color": "#1f2d3d"},
    )
    x = (start[0] + end[0]) / 2
    y = (start[1] + end[1]) / 2 + 0.16
    ax.text(x, y, label, ha="center", va="bottom", fontsize=9, color="#1f2d3d")


def save_adapter_uml() -> Path:
    """Save the required UML class diagram for the Adapter pattern."""
    path = OUTPUTS / "lab5_adapter_uml.png"
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("Adapter pattern class diagram", fontsize=14, weight="bold", pad=12)

    draw_class_box(
        ax,
        (0.5, 3.7),
        2.6,
        1.5,
        "<<Protocol>>\nEuropeanSocket",
        ["+ provide_230v(): str"],
        "#e8f6f3",
    )
    draw_class_box(
        ax,
        (3.8, 3.7),
        2.6,
        1.5,
        "PowerAdapter",
        ["- plug: AmericanPlug", "+ provide_230v(): str"],
        "#fef9e7",
    )
    draw_class_box(
        ax,
        (7.0, 3.7),
        2.5,
        1.5,
        "AmericanPlug",
        ["+ device_name: str", "+ provide_110v(): str"],
        "#fdebd0",
    )
    draw_class_box(
        ax,
        (3.8, 0.9),
        2.6,
        1.45,
        "LaptopCharger",
        ["- socket: EuropeanSocket", "+ charge(): str"],
        "#ebf5fb",
    )

    arrow(ax, (3.8, 4.45), (3.1, 4.45), "implements")
    arrow(ax, (6.4, 4.45), (7.0, 4.45), "wraps")
    arrow(ax, (5.1, 2.35), (5.1, 3.7), "uses")

    ax.text(
        5,
        0.25,
        "The adapter converts an incompatible 110V interface into the expected 230V interface.",
        ha="center",
        fontsize=10,
        color="#2c3e50",
    )
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def run_command_to_text(command: list[str], output_path: Path) -> None:
    """Run a command from the repository root and store its output."""
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
    output_path.write_text(
        "$ " + " ".join(command) + "\n" + completed.stdout + completed.stderr,
        encoding="utf-8",
    )


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)

    genetic_results = run_mutation_experiment()
    save_fitness_plot(genetic_results)
    save_adapter_uml()

    write_csv(
        OUTPUTS / "lab5_genetic_results.csv",
        ("mutation_rate", "seed", "best", "generations", "final_fitness", "solved"),
        (
            (
                f"{result.mutation_rate:.2f}",
                result.seed,
                result.best,
                result.generations,
                result.fitness_history[-1],
                result.solved,
            )
            for result in genetic_results
        ),
    )
    write_csv(
        OUTPUTS / "lab5_pi_results.csv",
        ("samples", "inside_circle", "pi_estimate", "absolute_error", "seed"),
        (
            (
                result.samples,
                result.inside_circle,
                f"{result.estimate:.6f}",
                f"{result.absolute_error:.6f}",
                result.seed,
            )
            for result in run_pi_experiment()
        ),
    )
    write_csv(OUTPUTS / "lab5_adapter_mapping.csv", ("analogue", "code_element"), analogy_mapping())

    (OUTPUTS / "lab5_adapter_demo.txt").write_text(demo_adapter() + "\n", encoding="utf-8")
    run_command_to_text(
        [sys.executable, "lab-5/genetic_password.py"],
        OUTPUTS / "lab5_genetic_demo.txt",
    )
    run_command_to_text(
        [sys.executable, "lab-5/monte_carlo_pi.py"],
        OUTPUTS / "lab5_monte_carlo_demo.txt",
    )

    print("generated Lab 5 assets")


if __name__ == "__main__":
    main()
