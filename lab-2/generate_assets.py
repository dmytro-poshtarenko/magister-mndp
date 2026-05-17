"""Generate Lab 2 visual assets and metric snapshots."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFont

from tools.figures import activate_headless_matplotlib_backend, default_figure_dpi, lab_outputs_dir

activate_headless_matplotlib_backend()

from matplotlib import patches  # noqa: E402
from matplotlib import pyplot as plt  # noqa: E402


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _load_lab_module(repo: Path):
    module_path = repo / "lab-2" / "news_aggregator.py"
    spec = importlib.util.spec_from_file_location("lab2_news_aggregator_assets", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {module_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_plantuml_source(out_dir: Path) -> Path:
    source = """@startuml
skinparam componentStyle rectangle
title News Aggregator Component Diagram

component "NewsAggregator" as Aggregator
component "SourceFactory" as Factory
component "RSSSource" as RSS
component "SocialAPISource" as Social
component "WebsiteSource" as Website
interface "NewsSource" as INewsSource
interface "DeduplicationStrategy" as IDedup
interface "RankingStrategy" as IRanking
component "UrlTitleDeduplicationStrategy" as UrlDedup
component "KeywordRankingStrategy" as KeywordRanking
component "AggregationObserver" as Observer
database "Aggregated Feed" as Feed

Factory ..> INewsSource : creates
RSS ..|> INewsSource
Social ..|> INewsSource
Website ..|> INewsSource
Aggregator --> INewsSource : fetch()
Aggregator --> IDedup : apply()
Aggregator --> IRanking : rank()
UrlDedup ..|> IDedup
KeywordRanking ..|> IRanking
Aggregator --> Observer : emits events
Aggregator --> Feed : produces
@enduml
"""
    path = out_dir / "news_aggregator_component_diagram.puml"
    path.write_text(source, encoding="utf-8")
    return path


def fig_component_diagram(out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(13, 8))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 8)
    ax.axis("off")

    def component(x: float, y: float, w: float, h: float, label: str, color: str) -> None:
        rect = patches.FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.04,rounding_size=0.10",
            linewidth=1.2,
            edgecolor="#1f2933",
            facecolor=color,
        )
        ax.add_patch(rect)
        ax.add_patch(
            patches.Rectangle(
                (x + 0.14, y + h - 0.24),
                0.28,
                0.14,
                fill=False,
                lw=0.9,
            )
        )
        ax.add_patch(
            patches.Rectangle(
                (x + 0.14, y + h - 0.42),
                0.28,
                0.14,
                fill=False,
                lw=0.9,
            )
        )
        ax.text(x + w / 2, y + h - 0.22, "«component»", ha="center", va="center", fontsize=7)
        ax.text(x + w / 2, y + h / 2 - 0.08, label, ha="center", va="center", fontsize=9)

    def interface(x: float, y: float, label: str) -> None:
        circle = patches.Circle((x, y), 0.22, edgecolor="#1f2933", facecolor="#fff7e6", lw=1.1)
        ax.add_patch(circle)
        ax.text(x, y - 0.48, label, ha="center", va="center", fontsize=8)

    def arrow(start: tuple[float, float], end: tuple[float, float], label: str = "") -> None:
        ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "->", "lw": 1.15})
        if label:
            mx = (start[0] + end[0]) / 2
            my = (start[1] + end[1]) / 2
            ax.text(
                mx,
                my + 0.15,
                label,
                fontsize=7,
                ha="center",
                bbox={"boxstyle": "round,pad=0.18", "facecolor": "white", "edgecolor": "none"},
            )

    def dashed_arrow(start: tuple[float, float], end: tuple[float, float], label: str = "") -> None:
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={"arrowstyle": "->", "lw": 1.05, "linestyle": "--"},
        )
        if label:
            mx = (start[0] + end[0]) / 2
            my = (start[1] + end[1]) / 2
            ax.text(
                mx,
                my + 0.15,
                label,
                fontsize=7,
                ha="center",
                bbox={"boxstyle": "round,pad=0.18", "facecolor": "white", "edgecolor": "none"},
            )

    ax.text(2.1, 7.1, "Source layer", fontsize=10, weight="bold", ha="center")
    ax.text(6.35, 7.1, "Aggregation core", fontsize=10, weight="bold", ha="center")
    ax.text(10.5, 7.1, "Processing layer", fontsize=10, weight="bold", ha="center")

    component(0.5, 5.95, 2.4, 0.82, "SourceFactory", "#e8f8f5")
    interface(3.7, 6.35, "NewsSource")
    component(0.5, 4.65, 2.4, 0.82, "RSSSource", "#f4f6f7")
    component(0.5, 3.35, 2.4, 0.82, "SocialAPISource", "#f4f6f7")
    component(0.5, 2.05, 2.4, 0.82, "WebsiteSource", "#f4f6f7")

    component(5.0, 4.6, 2.7, 1.05, "NewsAggregator", "#d6eaf8")
    component(5.0, 1.35, 2.7, 0.9, "Aggregated Feed", "#eaf2f8")

    interface(9.1, 5.85, "DeduplicationStrategy")
    component(10.0, 5.45, 2.4, 0.82, "UrlTitleDedup", "#fdebd0")
    interface(9.1, 4.1, "RankingStrategy")
    component(10.0, 3.7, 2.4, 0.82, "KeywordRanking", "#fdebd0")
    component(9.6, 1.95, 2.4, 0.82, "AggregationObserver", "#f9e79f")

    arrow((2.9, 6.36), (3.48, 6.36), "creates")
    dashed_arrow((2.9, 5.05), (3.48, 6.18), "implements")
    dashed_arrow((2.9, 3.76), (3.48, 6.18))
    dashed_arrow((2.9, 2.46), (3.48, 6.18))

    arrow((3.92, 6.35), (5.0, 5.18), "fetches")
    arrow((7.7, 5.18), (8.88, 5.85), "deduplicate")
    arrow((9.32, 5.85), (10.0, 5.85))
    arrow((7.7, 4.95), (8.88, 4.1), "rank")
    arrow((9.32, 4.1), (10.0, 4.1))
    arrow((6.35, 4.6), (6.35, 2.25), "produces")
    arrow((7.7, 4.72), (9.6, 2.45), "events")

    ax.set_title("UML Component Diagram: News Aggregator", fontsize=14, pad=12)
    out = out_dir / "news_aggregator_component_diagram.png"
    plt.savefig(out, dpi=default_figure_dpi(), bbox_inches="tight")
    plt.close()
    return out


def fig_source_distribution(out_dir: Path, news_module) -> Path:
    observer = news_module.MemoryObserver()
    aggregator = news_module.build_demo_aggregator(observer)
    items = aggregator.aggregate()
    counts: dict[str, int] = {}
    for item in items:
        counts[item.source_type.value] = counts.get(item.source_type.value, 0) + 1

    labels = list(counts)
    values = [counts[label] for label in labels]
    plt.figure(figsize=(7, 4.5))
    bars = plt.bar(labels, values, color=["#3498db", "#2ecc71", "#f39c12"])
    plt.title("Aggregated items by source type")
    plt.xlabel("Source type")
    plt.ylabel("Number of unique items")
    plt.ylim(0, max(values) + 1)
    for bar, value in zip(bars, values, strict=True):
        plt.text(bar.get_x() + bar.get_width() / 2, value + 0.05, str(value), ha="center")
    plt.grid(axis="y", linestyle=":", alpha=0.5)
    plt.tight_layout()
    out = out_dir / "source_distribution.png"
    plt.savefig(out, dpi=default_figure_dpi())
    plt.close()
    return out


def run_command_to_file(command: list[str], cwd: Path, out_path: Path) -> int:
    completed = subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=False)
    body = completed.stdout + completed.stderr
    out_path.write_text("$ " + " ".join(command) + "\n" + body, encoding="utf-8")
    return completed.returncode


def terminal_image_from_text(text_path: Path, image_path: Path) -> Path:
    text = text_path.read_text(encoding="utf-8")
    lines: list[str] = []
    for line in text.splitlines():
        wrapped = wrap(line, width=95) or [""]
        lines.extend(wrapped)
    lines = lines[:32]

    width = 1280
    line_height = 28
    padding = 34
    height = padding * 2 + line_height * (len(lines) + 1)
    image = Image.new("RGB", (width, height), "#101820")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("Menlo.ttc", 18)
    except OSError:
        font = ImageFont.load_default()

    draw.rounded_rectangle((14, 14, width - 14, height - 14), radius=18, outline="#2d3748", width=2)
    draw.text((padding, padding - 8), "Lab 2 test run", fill="#f7fafc", font=font)
    y = padding + line_height
    for line in lines:
        color = "#9ae6b4" if "passed" in line.lower() else "#e2e8f0"
        if "failed" in line.lower() or "error" in line.lower():
            color = "#feb2b2"
        draw.text((padding, y), line, fill=color, font=font)
        y += line_height
    image.save(image_path)
    return image_path


def write_metrics(repo: Path, out_dir: Path) -> None:
    mi_out = out_dir / "maintainability_index.txt"
    cc_out = out_dir / "cyclomatic_complexity.txt"
    run_command_to_file(
        [sys.executable, "-m", "radon", "mi", "lab-2/news_aggregator.py", "-s"],
        repo,
        mi_out,
    )
    run_command_to_file(
        [sys.executable, "-m", "radon", "cc", "lab-2/news_aggregator.py", "-s"],
        repo,
        cc_out,
    )


def main() -> None:
    repo = _repo_root()
    out_dir = lab_outputs_dir(repo, 2)
    news_module = _load_lab_module(repo)
    write_plantuml_source(out_dir)
    fig_component_diagram(out_dir)
    fig_source_distribution(out_dir, news_module)
    pytest_out = out_dir / "test_results.txt"
    run_command_to_file([sys.executable, "-m", "pytest", "-q"], repo, pytest_out)
    terminal_image_from_text(pytest_out, out_dir / "test_results_terminal.png")
    write_metrics(repo, out_dir)
    print(f"Wrote assets to {out_dir}")


if __name__ == "__main__":
    main()
