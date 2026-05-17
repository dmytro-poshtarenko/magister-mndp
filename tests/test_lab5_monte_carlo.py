from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lab5_monte_carlo_pi",
    ROOT / "lab-5" / "monte_carlo_pi.py",
)
assert SPEC is not None and SPEC.loader is not None
monte = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = monte
SPEC.loader.exec_module(monte)


def test_estimate_pi_is_reproducible() -> None:
    first = monte.estimate_pi(5_000, seed=123)
    second = monte.estimate_pi(5_000, seed=123)

    assert first == second


def test_estimate_pi_is_reasonably_close_for_fixed_seed() -> None:
    result = monte.estimate_pi(20_000, seed=2026)

    assert abs(result.estimate - math.pi) < 0.05
    assert result.inside_circle <= result.samples


def test_sample_count_must_be_positive() -> None:
    try:
        monte.estimate_pi(0)
    except ValueError as error:
        assert str(error) == "samples must be positive"
    else:
        raise AssertionError("ValueError was not raised")
