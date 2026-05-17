from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lab6_little_law_model",
    ROOT / "lab-6" / "little_law_model.py",
)
assert SPEC is not None and SPEC.loader is not None
little = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = little
SPEC.loader.exec_module(little)


def test_default_model_matches_assignment_values() -> None:
    model = little.default_little_law_model()

    assert model.arrival_rate == 50.0
    assert model.response_time == 0.2
    assert model.expected_requests == 10.0


def test_little_law_model_rejects_invalid_values() -> None:
    try:
        little.LittleLawModel(arrival_rate=0.0, response_time=0.2)
    except ValueError as error:
        assert str(error) == "arrival_rate must be positive"
    else:
        raise AssertionError("ValueError was not raised")
