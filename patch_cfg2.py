import re
from pathlib import Path

p = Path("lab-1/generate_report_assets.py")
text = p.read_text(encoding="utf-8")

new_func = r'''def fig_cfg_bubble_sketch(out_dir: Path) -> None:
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
'''

pat = re.compile(
    r"def fig_cfg_bubble_sketch\(out_dir: Path\) -> None:.*?(?=\n\ndef write_environment)",
    re.DOTALL,
)

m = pat.search(text)
if m:
    # Use lambda to avoid processing backslashes in replacement string
    text = pat.sub(lambda _: new_func.strip() + "\n\n", text)
    p.write_text(text, encoding="utf-8")
    print("Patched successfully.")
else:
    print("Could not find function to patch.")
