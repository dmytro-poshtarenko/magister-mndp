"""Behavior tests for the corrected static-analysis example."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_MODULE_PATH = Path(__file__).resolve().parents[1] / "lab-4" / "static_analysis_after.py"
_SPEC = importlib.util.spec_from_file_location("lab4_static_analysis_after", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
static_after = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = static_after
_SPEC.loader.exec_module(static_after)


def test_format_user_label_for_known_user() -> None:
    assert static_after.format_user_label(1) == "age=25"


def test_format_user_label_for_unknown_user() -> None:
    assert static_after.format_user_label(999) == "age=unknown"


def test_average_handles_empty_and_non_empty_lists() -> None:
    assert static_after.average([]) == 0.0
    assert static_after.average([2, 4, 6]) == 4.0
