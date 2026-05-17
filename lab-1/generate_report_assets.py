"""Generate figures for Lab 1 report. Run: python lab-1/generate_report_assets.py from repo root."""
from __future__ import annotations

import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
from matplotlib import patches
from matplotlib import pyplot as plt

from tools.figures import activate_headless_matplotlib_backend, default_figure_dpi, lab_outputs_dir


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _load_times(csv_path: Path) -> tuple[list[int], list[float], list[float]]:
    ns, tb, tq = [], [], []
    for row in csv_path.read_text(encoding="utf-8").splitlines()[1:]:
        if not row.strip():
            continue
        p = row.split(",")
        ns.append(int(p[0]))
        tb.append(float(p[1]))
        tq.append(float(p[2]))
    return ns, tb, tq


def fig_time_vs_n(out_dir: Path, ns: list[int], tb: list[float], tq: list[float]) -> None:
    activate_headless_matplotlib_backend()
    plt.rcParams.update({"font.size": 11})
    plt.figure(figsize=(8, 5))
    plt.plot(ns, tb, "o-", color="#c0392b", label="Bubble sort", linewidth=2, markersize=7)
    plt.plot(ns, tq, "s-", color="#2980b9", label="Quick sort", linewidth=2, markersize=7)
    plt.xlabel("Розмір вхідних даних N")
    plt.ylabel("Середній час виконання t, с")
    plt.title("Залежність часу сортування від N (10 прогонів, випадкові цілі)")
    plt.legend()
    plt.grid(True, linestyle=":", alpha=0.65)
    plt.tight_layout()
    p = out_dir / "report_fig_time_vs_n.png"
    plt.savefig(p, dpi=default_figure_dpi())
    plt.close()
    print(f"Wrote {p}")


def fig_loglog_fit(out_dir: Path, ns: list[float], tb: list[float], tq: list[float]) -> None:
    activate_headless_matplotlib_backend()
    nb = np.array(ns, dtype=float)
    yb = np.maximum(np.array(tb), 1e-12)
    yq = np.maximum(np.array(tq), 1e-12)
    lb = np.polyfit(np.log(nb), np.log(yb), 1)
    lq = np.polyfit(np.log(nb), np.log(yq), 1)
    xs = np.linspace(nb.min(), nb.max(), 80)
    plt.figure(figsize=(8, 5))
    plt.loglog(nb, yb, "o", color="#c0392b", label="Bubble (виміри)")
    plt.loglog(nb, yq, "s", color="#2980b9", label="Quick (виміри)")
    b_lbl = f"Bubble: нахил ≈ {lb[0]:.2f}"
    q_lbl = f"Quick: нахил ≈ {lq[0]:.2f}"
    plt.loglog(
        xs,
        np.exp(lb[1]) * xs**lb[0],
        "--",
        color="#922b21",
        label=b_lbl,
    )
    plt.loglog(
        xs,
        np.exp(lq[1]) * xs**lq[0],
        "--",
        color="#1f618d",
        label=q_lbl,
    )
    plt.xlabel("N")
    plt.ylabel("Середній час t, с")
    plt.title("Логарифмічне представлення та степенева апроксимація")
    plt.legend(fontsize=9)
    plt.grid(True, which="both", linestyle=":", alpha=0.6)
    plt.tight_layout()
    p = out_dir / "report_fig_loglog_fit.png"
    plt.savefig(p, dpi=default_figure_dpi())
    plt.close()
    print(f"Wrote {p}")


def fig_mccabe_bars(out_dir: Path) -> None:
    activate_headless_matplotlib_backend()
    labels = ["bubble_sort", "quick_sort", "_lomuto_partition"]
    values = [5, 4, 3]
    colors = ["#c0392b", "#2980b9", "#27ae60"]
    plt.figure(figsize=(7, 4.5))
    x = np.arange(len(labels))
    plt.bar(x, values, color=colors)
    plt.xticks(x, labels, rotation=15)
    plt.ylabel("Cyclomatic complexity (radon)")
    plt.title("Цикломатична складність функцій (lab-1/sort_algorithms.py)")
    for i, v in enumerate(values):
        plt.text(i, v + 0.08, str(v), ha="center", fontsize=11)
    plt.ylim(0, max(values) + 1)
    plt.grid(True, axis="y", linestyle=":", alpha=0.6)
    plt.tight_layout()
    p = out_dir / "report_fig_mccabe_bars.png"
    plt.savefig(p, dpi=default_figure_dpi())
    plt.close()
    print(f"Wrote {p}")


def fig_cfg_bubble_sketch(out_dir: Path) -> None:
    """CFG sketch for bubble_sort: clean top-down layout."""
    activate_headless_matplotlib_backend()
    fig, ax = plt.subplots(figsize=(8, 11))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")
    ap = {"arrowstyle": "->", "lw": 1.2}

    def box(x: float, y: float, w: float, h: float, text: str) -> None:
        r = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.15",
            linewidth=1.2, edgecolor="black", facecolor="#ecf0f1",
        )
        ax.add_patch(r)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)

    def diamond(x: float, y: float, w: float, h: float, text: str) -> None:
        cx, cy = x + w / 2, y + h / 2
        poly = np.array([[cx, y + h], [x + w, cy], [cx, y], [x, cy]])
        ax.add_patch(
            patches.Polygon(
                poly, closed=True, facecolor="#fdebd0",
                edgecolor="black", linewidth=1.1,
            )
        )
        ax.text(cx, cy, text, ha="center", va="center", fontsize=8)

    # Coordinates
    cx = 4.0
    box(cx - 1.5, 10.5, 3.0, 0.6, "Початок\nbubble_sort")
    box(cx - 1.5, 9.0, 3.0, 0.6, "for i in range(n)")
    box(cx - 1.5, 7.5, 3.0, 0.6, "swapped := False")
    box(cx - 1.75, 6.0, 3.5, 0.6, "for j in 0 .. n-i-2")
    diamond(cx - 2.0, 4.0, 4.0, 1.0, "values[j] >\nvalues[j+1]?")
    box(7.0, 4.2, 2.2, 0.6, "swap(j, j+1)")
    diamond(cx - 1.5, 2.0, 3.0, 1.0, "not\nswapped?")
    box(cx - 1.5, 0.5, 3.0, 0.6, "Кінець\nфункції")

    # Main vertical arrows
    ax.annotate("", xy=(cx, 9.6), xytext=(cx, 10.5), arrowprops=ap)
    ax.annotate("", xy=(cx, 8.1), xytext=(cx, 9.0), arrowprops=ap)
    ax.annotate("", xy=(cx, 6.6), xytext=(cx, 7.5), arrowprops=ap)
    ax.annotate("", xy=(cx, 5.0), xytext=(cx, 6.0), arrowprops=ap)
    ax.annotate("", xy=(cx, 1.1), xytext=(cx, 2.0), arrowprops=ap)

    # values[j] > values[j+1]? -> swap (Так)
    ax.annotate("", xy=(7.0, 4.5), xytext=(cx + 2.0, 4.5), arrowprops=ap)
    ax.text(6.5, 4.7, "Так", fontsize=8)

    # swap -> for j (Наступне j)
    ax.add_patch(patches.FancyArrowPatch(
        (8.1, 4.8), (cx + 1.0, 6.0),
        connectionstyle="arc3,rad=0.3", arrowstyle="->", lw=1.2, mutation_scale=12
    ))
    ax.text(7.6, 5.8, "наступне j", fontsize=8)

    # values[j] > values[j+1]? -> for j (Ні)
    ax.add_patch(patches.FancyArrowPatch(
        (cx - 2.0, 4.5), (cx - 1.0, 6.0),
        connectionstyle="arc3,rad=-0.3", arrowstyle="->", lw=1.2, mutation_scale=12
    ))
    ax.text(2.0, 5.3, "Ні", fontsize=8)

    # for j -> not swapped? (Кінець циклу j)
    ax.add_patch(patches.FancyArrowPatch(
        (cx + 1.75, 6.3), (cx + 1.0, 3.0),
        connectionstyle="arc3,rad=-0.5", arrowstyle="->", lw=1.2, mutation_scale=12, linestyle="--"
    ))
    ax.text(6.0, 3.8, "кінець циклу j", fontsize=8)

    # not swapped? -> Кінець (Так)
    ax.text(cx + 0.3, 1.6, "Так\n(break)", fontsize=8)

    # not swapped? -> for i (Ні)
    ax.add_patch(patches.FancyArrowPatch(
        (cx - 1.5, 2.5), (cx - 1.5, 9.3),
        connectionstyle="arc3,rad=-0.4", arrowstyle="->", lw=1.2, mutation_scale=12
    ))
    ax.text(1.2, 5.9, "Ні (наступне i)", fontsize=8)

    # for i -> Кінець (Кінець циклу i)
    ax.add_patch(patches.FancyArrowPatch(
        (cx + 1.5, 9.3), (cx + 1.5, 0.8),
        connectionstyle="arc3,rad=0.5", arrowstyle="->", lw=1.2, mutation_scale=12, linestyle="--"
    ))
    ax.text(8.3, 8.0, "кінець циклу i", fontsize=8)

    plt.title("Спрощена схема потоку керування (фрагмент bubble_sort)", fontsize=11, pad=12)
    p = out_dir / "report_fig_cfg_bubble.png"
    plt.savefig(p, dpi=default_figure_dpi(), bbox_inches="tight")
    plt.close()
    print(f"Wrote {p}")



def write_environment(repo: Path, out_dir: Path) -> None:
    lines = [
        f"sys.version: {sys.version}",
        f"platform: {platform.platform()}",
        f"machine: {platform.machine()}",
        f"processor: {platform.processor() or 'n/a'}",
        f"python: {sys.executable}",
    ]
    try:
        ver = subprocess.run(
            [sys.executable, "--version"],
            capture_output=True,
            text=True,
            check=True,
        )
        lines.append(ver.stdout.strip())
    except subprocess.CalledProcessError:
        pass
    p = out_dir / "report_environment.txt"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {p}")


def main() -> None:
    repo = _repo_root()
    out_dir = lab_outputs_dir(repo, lab_index=1)
    csv_path = out_dir / "benchmark_sort.csv"
    if not csv_path.is_file():
        raise SystemExit(f"Missing {csv_path}; run lab-1/benchmark_sort.py first.")
    ns, tb, tq = _load_times(csv_path)
    fig_time_vs_n(out_dir, ns, tb, tq)
    fig_loglog_fit(out_dir, [float(x) for x in ns], tb, tq)
    fig_mccabe_bars(out_dir)
    fig_cfg_bubble_sketch(out_dir)
    write_environment(repo, out_dir)
    radon_json = subprocess.run(
        [sys.executable, "-m", "radon", "cc", str(repo / "lab-1" / "sort_algorithms.py"), "-j"],
        cwd=str(repo),
        capture_output=True,
        text=True,
        check=True,
    )
    (out_dir / "report_radon_snapshot.json").write_text(radon_json.stdout, encoding="utf-8")
    print(f"Wrote {out_dir / 'report_radon_snapshot.json'}")


if __name__ == "__main__":
    main()
