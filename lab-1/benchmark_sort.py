"""Lab 1 Task 2: empirical comparison of BubbleSort vs QuickSort.

Hypothesis:
    On uniformly random integer arrays, QuickSort average time grows roughly as
    O(n log n) while BubbleSort grows roughly as O(n^2). For sufficiently large n,
    QuickSort therefore completes orders of magnitude faster than BubbleSort under
    identical hardware and input distributions.

Run from repository root (editable install recommended)::

    python lab-1/benchmark_sort.py
"""

from __future__ import annotations

import csv
import importlib.util
import random
import statistics
import time
from pathlib import Path

from matplotlib import pyplot as plt

from tools.figures import activate_headless_matplotlib_backend, default_figure_dpi, lab_outputs_dir

_LAB1_DIR = Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location(
    "lab1_sort_algorithms",
    _LAB1_DIR / "sort_algorithms.py",
)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("Cannot load lab-1/sort_algorithms.py")
_mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_mod)
bubble_sort = _mod.bubble_sort
quick_sort = _mod.quick_sort

RUNS = 10
# Upper sizes chosen so BubbleSort finishes in reasonable wall-clock time on typical laptops.
SIZES = (100, 500, 1000, 2000, 4000)
VALUE_RANGE = (0, 10_000)


def _rand_list(n: int, seed: int) -> list[int]:
    rng = random.Random(seed)
    lo, hi = VALUE_RANGE
    return [rng.randint(lo, hi) for _ in range(n)]


def _bench_one(sort_fn, data: list[int], *, in_place: bool) -> float:
    if in_place:
        work = list(data)
        t0 = time.perf_counter()
        sort_fn(work)
        return time.perf_counter() - t0
    t0 = time.perf_counter()
    sort_fn(data)
    return time.perf_counter() - t0


def main() -> None:
    activate_headless_matplotlib_backend()
    repo_root = Path(__file__).resolve().parents[1]
    out_dir = lab_outputs_dir(repo_root, lab_index=1)

    rows: list[tuple[int, float, float]] = []
    print("size_n\tmean_bubble_sec\tmean_quick_sec")
    for n in SIZES:
        bubble_times: list[float] = []
        quick_times: list[float] = []
        for r in range(RUNS):
            base = _rand_list(n, seed=10_000 * n + r)
            bubble_times.append(_bench_one(bubble_sort, base, in_place=True))
            quick_times.append(_bench_one(quick_sort, base, in_place=False))
        mb = statistics.mean(bubble_times)
        mq = statistics.mean(quick_times)
        rows.append((n, mb, mq))
        print(f"{n}\t{mb:.6f}\t{mq:.6f}")

    csv_path = out_dir / "benchmark_sort.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n", "mean_time_bubble_sort_s", "mean_time_quick_sort_s"])
        w.writerows(rows)

    sizes = [r[0] for r in rows]
    plt.figure(figsize=(8, 5))
    plt.plot(sizes, [r[1] for r in rows], marker="o", label="Bubble sort")
    plt.plot(sizes, [r[2] for r in rows], marker="s", label="Quick sort")
    plt.xlabel("Input size N")
    plt.ylabel("Mean wall time (s)")
    plt.title("Lab 1: sorting comparison (10 runs per N, random integers)")
    plt.legend()
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    png_path = out_dir / "benchmark_sort.png"
    plt.savefig(png_path, dpi=default_figure_dpi())
    plt.close()
    print(f"Wrote {png_path} and {csv_path}")


if __name__ == "__main__":
    main()
