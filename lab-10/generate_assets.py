"""Generate required Lab 10 report artefacts."""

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

import matplotlib.patches as patches
import matplotlib.pyplot as plt

from c4_model import all_levels, bottlenecks
from dining_philosophers import (
    build_dining_philosophers,
    forced_deadlock_trace,
    run_deadlock_experiment,
    run_token_game,
)

OUTPUTS = Path(__file__).resolve().parent / "outputs"


def run_command_to_text(command: list[str], output_path: Path) -> None:
    """Run a command from the repository root and store its output."""
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
    output_path.write_text(
        "$ " + " ".join(command) + "\n" + completed.stdout + completed.stderr,
        encoding="utf-8",
    )


def box(ax, x: float, y: float, w: float, h: float, text: str, color: str) -> None:
    """Draw one rounded diagram node."""
    item = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.04",
        linewidth=1.3,
        edgecolor="#1f2d3d",
        facecolor=color,
    )
    ax.add_patch(item)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8, wrap=True)


def arrow(ax, start: tuple[float, float], end: tuple[float, float], label: str = "") -> None:
    """Draw an arrow and optional label."""
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops={"arrowstyle": "->", "lw": 1.0, "color": "#1f2d3d"},
    )
    if label:
        ax.text(
            (start[0] + end[0]) / 2,
            (start[1] + end[1]) / 2 + 0.12,
            label,
            ha="center",
            fontsize=7,
            color="#1f2d3d",
        )


def draw_c4_context() -> Path:
    """Save C4 context diagram."""
    path = OUTPUTS / "lab10_c4_context.png"
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("C4 Level 1: System Context", fontsize=14, weight="bold")
    box(ax, 3.6, 2.4, 2.8, 1.1, "Drone Fleet\nManagement System", "#fef9e7")
    nodes = [
        (0.4, 4.5, "Fleet\nOperator", "#ebf5fb"),
        (7.3, 4.5, "Autonomous\nDrones", "#fdebd0"),
        (0.4, 0.6, "Identity\nProvider", "#e8f6f3"),
        (3.7, 0.4, "Weather\nAPI", "#e8f6f3"),
        (7.3, 0.6, "Map\nProvider", "#e8f6f3"),
        (7.2, 2.4, "Emergency\nNotification", "#fadbd8"),
    ]
    for x, y, text, color in nodes:
        box(ax, x, y, 2.0, 0.8, text, color)
    arrow(ax, (2.4, 4.9), (3.6, 3.25), "plans")
    arrow(ax, (6.4, 3.25), (7.3, 4.8), "commands")
    arrow(ax, (1.4, 1.4), (3.7, 2.55), "auth")
    arrow(ax, (4.7, 1.2), (4.9, 2.4), "forecast")
    arrow(ax, (7.4, 1.4), (6.3, 2.55), "maps")
    arrow(ax, (6.4, 2.95), (7.2, 2.8), "alerts")
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def draw_c4_container() -> Path:
    """Save C4 container diagram."""
    path = OUTPUTS / "lab10_c4_containers.png"
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("C4 Level 2: Containers", fontsize=14, weight="bold")
    layout = {
        "web": (0.5, 5.4, "Web\nDashboard", "#ebf5fb"),
        "mobile": (0.5, 3.9, "Mobile\nField App", "#ebf5fb"),
        "gateway": (3.2, 4.6, "API\nGateway", "#fef9e7"),
        "planning": (5.8, 5.3, "Mission Planning\nService", "#e8f6f3"),
        "telemetry": (5.8, 3.7, "Telemetry Ingestion\nService", "#e8f6f3"),
        "dispatcher": (5.8, 2.0, "Command\nDispatcher", "#e8f6f3"),
        "broker": (8.6, 3.7, "Message\nBroker", "#fdebd0"),
        "database": (8.6, 1.8, "Fleet\nDatabase", "#fadbd8"),
    }
    for x, y, text, color in layout.values():
        box(ax, x, y, 2.0, 0.9, text, color)
    arrow(ax, (2.5, 5.8), (3.2, 5.2), "HTTPS")
    arrow(ax, (2.5, 4.3), (3.2, 5.0), "HTTPS")
    arrow(ax, (5.2, 5.2), (5.8, 5.7), "missions")
    arrow(ax, (5.2, 4.9), (5.8, 4.15), "queries")
    arrow(ax, (7.8, 5.55), (8.6, 4.35), "events")
    arrow(ax, (7.8, 4.05), (8.6, 4.05), "streams")
    arrow(ax, (8.6, 3.95), (7.8, 2.45), "commands")
    arrow(ax, (6.8, 3.7), (8.6, 2.25), "writes")
    arrow(ax, (6.8, 5.3), (8.6, 2.55), "stores")
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def draw_c4_component() -> Path:
    """Save C4 component diagram."""
    path = OUTPUTS / "lab10_c4_components.png"
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("C4 Level 3: Mission Planning Components", fontsize=14, weight="bold")
    layout = {
        "controller": (0.5, 3.8, "Mission\nController", "#fef9e7"),
        "optimizer": (3.5, 3.8, "Route\nOptimizer", "#e8f6f3"),
        "validator": (6.6, 4.6, "No-Fly-Zone\nValidator", "#ebf5fb"),
        "weather": (6.6, 3.1, "Weather Risk\nAdapter", "#ebf5fb"),
        "repository": (3.5, 1.4, "Mission\nRepository", "#fadbd8"),
        "publisher": (6.6, 1.4, "Command\nPublisher", "#fdebd0"),
    }
    for x, y, text, color in layout.values():
        box(ax, x, y, 2.0, 0.9, text, color)
    arrow(ax, (2.5, 4.25), (3.5, 4.25), "route request")
    arrow(ax, (5.5, 4.35), (6.6, 4.95), "validate")
    arrow(ax, (5.5, 4.05), (6.6, 3.55), "risk")
    arrow(ax, (1.5, 3.8), (4.2, 2.3), "save")
    arrow(ax, (5.5, 1.85), (6.6, 1.85), "publish")
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def draw_petri_graph(*, safe: bool) -> Path:
    """Save a simplified Petri net graph."""
    path = OUTPUTS / ("lab10_petri_safe.png" if safe else "lab10_petri_unsafe.png")
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    title = "Safe Dining Philosophers Petri Net" if safe else "Unsafe Dining Philosophers Petri Net"
    ax.set_title(title, fontsize=14, weight="bold")
    center = (5, 3)
    radius = 2.1
    positions: dict[str, tuple[float, float]] = {}
    for index in range(5):
        angle = 1.57 + index * 1.256
        px = center[0] + radius * __import__("math").cos(angle)
        py = center[1] + radius * __import__("math").sin(angle)
        positions[f"P{index}"] = (px, py)
        circle = patches.Circle((px, py), 0.32, edgecolor="#1f2d3d", facecolor="#ebf5fb", lw=1.3)
        ax.add_patch(circle)
        ax.text(px, py, f"Think\n{index}", ha="center", va="center", fontsize=7)
        fx = center[0] + (radius - 1.0) * __import__("math").cos(angle + 0.55)
        fy = center[1] + (radius - 1.0) * __import__("math").sin(angle + 0.55)
        fork = patches.Circle((fx, fy), 0.23, edgecolor="#922b21", facecolor="#fdebd0", lw=1.1)
        ax.add_patch(fork)
        ax.text(fx, fy, f"F{index}", ha="center", va="center", fontsize=7)
        tx = center[0] + (radius + 0.75) * __import__("math").cos(angle)
        ty = center[1] + (radius + 0.75) * __import__("math").sin(angle)
        ax.add_patch(patches.Rectangle((tx - 0.22, ty - 0.16), 0.44, 0.32, color="#d5f5e3"))
        ax.text(tx, ty + 0.35, f"Take\n{index}", ha="center", va="center", fontsize=7)
        arrow(ax, (px, py), (tx, ty))
    if safe:
        circle = patches.Circle(center, 0.38, edgecolor="#1f2d3d", facecolor="#d7bde2", lw=1.3)
        ax.add_patch(circle)
        ax.text(center[0], center[1], "Waiter\n4", ha="center", va="center", fontsize=8)
    else:
        ax.text(
            5,
            0.45,
            "Deadlock is possible when every philosopher holds one fork.",
            ha="center",
            fontsize=9,
        )
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def trace_rows(trace) -> list[tuple[object, ...]]:
    """Convert trace steps to rows."""
    return [
        (
            item.step,
            item.fired_transition,
            "; ".join(item.enabled_before),
            item.deadlocked,
            str(item.marking_after),
        )
        for item in trace
    ]


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    draw_c4_context()
    draw_c4_container()
    draw_c4_component()
    draw_petri_graph(safe=False)
    draw_petri_graph(safe=True)

    for level in all_levels():
        write_csv(
            OUTPUTS / f"lab10_c4_{level.name.casefold()}_elements.csv",
            ("identifier", "name", "element_type", "description"),
            (
                (item.identifier, item.name, item.element_type, item.description)
                for item in level.elements
            ),
        )
        write_csv(
            OUTPUTS / f"lab10_c4_{level.name.casefold()}_relations.csv",
            ("source", "target", "label"),
            ((item.source, item.target, item.label) for item in level.relations),
        )
    write_csv(
        OUTPUTS / "lab10_bottlenecks.csv",
        ("component", "risk", "research_direction"),
        ((item.component, item.risk, item.research_direction) for item in bottlenecks()),
    )

    unsafe = build_dining_philosophers(safe=False)
    safe = build_dining_philosophers(safe=True)
    write_csv(
        OUTPUTS / "lab10_incidence_unsafe.csv",
        unsafe.incidence_matrix()[0].keys(),
        (row.values() for row in unsafe.incidence_matrix()),
    )
    write_csv(
        OUTPUTS / "lab10_incidence_safe.csv",
        safe.incidence_matrix()[0].keys(),
        (row.values() for row in safe.incidence_matrix()),
    )
    forced_trace = forced_deadlock_trace()
    safe_trace = run_token_game(safe=True, steps=10, seed=7)
    write_csv(
        OUTPUTS / "lab10_token_trace_unsafe.csv",
        ("step", "fired_transition", "enabled_before", "deadlocked", "marking_after"),
        trace_rows(forced_trace),
    )
    write_csv(
        OUTPUTS / "lab10_token_trace_safe.csv",
        ("step", "fired_transition", "enabled_before", "deadlocked", "marking_after"),
        trace_rows(safe_trace),
    )
    unsafe_summary = run_deadlock_experiment(safe=False)
    safe_summary = run_deadlock_experiment(safe=True)
    write_csv(
        OUTPUTS / "lab10_deadlock_experiment.csv",
        ("model_name", "runs", "deadlock_count", "success_count", "deadlock_probability"),
        (
            (
                item.model_name,
                item.runs,
                item.deadlock_count,
                item.success_count,
                f"{item.deadlock_probability:.4f}",
            )
            for item in (unsafe_summary, safe_summary)
        ),
    )
    summary = "\n".join(
        [
            f"Unsafe deadlock probability: {unsafe_summary.deadlock_probability:.4f}",
            f"Safe deadlock probability: {safe_summary.deadlock_probability:.4f}",
            f"Forced trace length: {len(forced_trace)}",
            f"Safe trace length: {len(safe_trace)}",
        ]
    )
    (OUTPUTS / "lab10_summary.txt").write_text(summary + "\n", encoding="utf-8")
    run_command_to_text([sys.executable, "lab-10/c4_model.py"], OUTPUTS / "lab10_c4_demo.txt")
    run_command_to_text([sys.executable, "lab-10/petri_net.py"], OUTPUTS / "lab10_petri_demo.txt")
    run_command_to_text(
        [sys.executable, "lab-10/dining_philosophers.py"],
        OUTPUTS / "lab10_dining_demo.txt",
    )
    print("generated Lab 10 assets")


if __name__ == "__main__":
    main()
