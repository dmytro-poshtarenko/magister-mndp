"""Generate required Lab 6 report artefacts."""

# ruff: noqa: E402, I001

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.figures import activate_headless_matplotlib_backend, default_figure_dpi  # noqa: E402
from tools.report_assets import write_csv  # noqa: E402

activate_headless_matplotlib_backend()

import matplotlib.pyplot as plt  # noqa: E402

from little_law_model import default_little_law_model  # noqa: E402
from server_simulation import simulate_server, verify_little_law  # noqa: E402

OUTPUTS = Path(__file__).resolve().parent / "outputs"


def save_active_requests_plot(simulation) -> Path:
    """Save the required active-request time series chart."""
    path = OUTPUTS / "lab6_active_requests.png"
    fig, ax = plt.subplots(figsize=(9, 5))
    times = [sample.time for sample in simulation.active_samples]
    active = [sample.active_requests for sample in simulation.active_samples]
    ax.plot(times, active, color="#1f618d", linewidth=1.8, marker="o", markersize=2.5)
    ax.axhline(
        simulation.target_arrival_rate * simulation.target_response_time,
        color="#922b21",
        linestyle="--",
        linewidth=1.4,
        label="L theory",
    )
    ax.set_title("Number of active requests over time")
    ax.set_xlabel("Time, s")
    ax.set_ylabel("Active requests")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def save_processing_time_histogram(simulation) -> Path:
    """Save the required processing-time distribution histogram."""
    path = OUTPUTS / "lab6_processing_time_histogram.png"
    fig, ax = plt.subplots(figsize=(9, 5))
    values = [request.processing_time for request in simulation.requests]
    ax.hist(values, bins=30, color="#239b56", alpha=0.82, edgecolor="white")
    ax.axvline(
        simulation.target_response_time,
        color="#922b21",
        linestyle="--",
        linewidth=1.4,
        label="Target W",
    )
    ax.set_title("Distribution of request processing time")
    ax.set_xlabel("Processing time, s")
    ax.set_ylabel("Request count")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend()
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
    model = default_little_law_model()
    simulation = simulate_server(
        arrival_rate=model.arrival_rate,
        response_time=model.response_time,
        duration=120.0,
        seed=2026,
    )
    verification = verify_little_law(simulation)

    save_active_requests_plot(simulation)
    save_processing_time_histogram(simulation)

    write_csv(
        OUTPUTS / "lab6_theoretical_model.csv",
        ("lambda", "W", "L_theory"),
        (
            (
                f"{model.arrival_rate:.3f}",
                f"{model.response_time:.3f}",
                f"{model.expected_requests:.3f}",
            ),
        ),
    )
    write_csv(
        OUTPUTS / "lab6_active_samples.csv",
        ("time", "active_requests"),
        ((f"{sample.time:.1f}", sample.active_requests) for sample in simulation.active_samples),
    )
    write_csv(
        OUTPUTS / "lab6_request_log.csv",
        ("request_id", "arrival_time", "end_time", "processing_time", "response_time"),
        (
            (
                request.request_id,
                f"{request.arrival_time:.6f}",
                f"{request.end_time:.6f}",
                f"{request.processing_time:.6f}",
                f"{request.response_time:.6f}",
            )
            for request in simulation.requests
        ),
    )
    write_csv(
        OUTPUTS / "lab6_verification.csv",
        (
            "L_theory",
            "lambda_measured",
            "W_measured",
            "L_calc",
            "L_measured",
            "relative_error",
        ),
        (
            (
                f"{verification.l_theory:.6f}",
                f"{verification.lambda_measured:.6f}",
                f"{verification.w_measured:.6f}",
                f"{verification.l_calculated:.6f}",
                f"{verification.l_measured:.6f}",
                f"{verification.relative_error:.6f}",
            ),
        ),
    )

    run_command_to_text(
        [sys.executable, "lab-6/little_law_model.py"],
        OUTPUTS / "lab6_little_law_demo.txt",
    )
    run_command_to_text(
        [sys.executable, "lab-6/server_simulation.py"],
        OUTPUTS / "lab6_simulation_demo.txt",
    )

    print("generated Lab 6 assets")


if __name__ == "__main__":
    main()
