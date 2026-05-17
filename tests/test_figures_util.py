"""Exercise ``tools.figures`` path helpers."""

from __future__ import annotations

from pathlib import Path

from tools import figures


def test_lab_outputs_dir_creates_lab_path(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    for i in range(1, 4):
        out = figures.lab_outputs_dir(repo, i)
        expected = repo / f"lab-{i}" / "outputs"
        assert out == expected
        assert expected.is_dir()
