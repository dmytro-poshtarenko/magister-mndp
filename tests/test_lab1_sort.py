"""Regression checks for Lab 1 sorting implementations."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_SORT_PATH = Path(__file__).resolve().parents[1] / "lab-1" / "sort_algorithms.py"
_SPEC = importlib.util.spec_from_file_location("lab1_sort_algorithms", _SORT_PATH)
assert _SPEC is not None and _SPEC.loader is not None
_sort_mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_sort_mod)
bubble_sort = _sort_mod.bubble_sort
quick_sort = _sort_mod.quick_sort


@pytest.mark.parametrize(
    "values",
    [
        [],
        [1],
        [3, 1, 2],
        list(range(20, 0, -1)),
        [5, 5, 5, 1],
    ],
)
def test_sort_matches_builtin(values: list[int]) -> None:
    expected = sorted(values)
    b = list(values)
    bubble_sort(b)
    assert b == expected
    assert quick_sort(values) == expected
