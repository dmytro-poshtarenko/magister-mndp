from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lab6_server_simulation",
    ROOT / "lab-6" / "server_simulation.py",
)
assert SPEC is not None and SPEC.loader is not None
simulation = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = simulation
SPEC.loader.exec_module(simulation)


def test_simulation_is_reproducible() -> None:
    first = simulation.simulate_server(seed=123, duration=20.0)
    second = simulation.simulate_server(seed=123, duration=20.0)

    assert first.requests == second.requests
    assert first.active_samples == second.active_samples


def test_simulation_collects_expected_measurements() -> None:
    result = simulation.simulate_server(seed=2026, duration=30.0)

    assert result.completed_requests > 1_000
    assert len(result.active_samples) == 30
    assert 45.0 < result.measured_arrival_rate < 55.0
    assert 0.18 < result.measured_response_time < 0.22
    assert result.measured_active_requests > 0


def test_verification_matches_little_law_with_small_error() -> None:
    result = simulation.simulate_server(seed=2026, duration=120.0)
    verification = simulation.verify_little_law(result)

    assert verification.l_theory == 10.0
    assert 9.0 < verification.l_calculated < 11.5
    assert 9.0 < verification.l_measured < 11.5
    assert verification.relative_error < 0.05


def test_invalid_simulation_parameters_raise_error() -> None:
    try:
        simulation.simulate_server(arrival_rate=-1.0)
    except ValueError as error:
        assert str(error) == "arrival_rate must be positive"
    else:
        raise AssertionError("ValueError was not raised")
