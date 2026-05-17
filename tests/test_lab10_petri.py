from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


petri = load_module("petri_net", "lab-10/petri_net.py")
dining = load_module("dining_philosophers", "lab-10/dining_philosophers.py")


def test_petri_transition_fire_updates_marking() -> None:
    net = petri.PetriNet({"Ready": 1, "Done": 0})
    net.add_transition("Finish", {"Ready": 1}, {"Done": 1})

    assert net.enabled_transitions() == ["Finish"]
    net.fire("Finish")

    assert net.marking_snapshot()["Ready"] == 0
    assert net.marking_snapshot()["Done"] == 1
    assert net.is_deadlocked()


def test_incidence_matrix_contains_output_minus_input() -> None:
    net = petri.PetriNet({"A": 1, "B": 0})
    net.add_transition("Move", {"A": 1}, {"B": 1})

    row = net.incidence_matrix()[0]

    assert row["transition"] == "Move"
    assert row["A"] == -1
    assert row["B"] == 1


def test_forced_unsafe_trace_reaches_deadlock() -> None:
    trace = dining.forced_deadlock_trace()

    assert len(trace) == dining.PHILOSOPHER_COUNT
    assert trace[-1].deadlocked
    assert all(step.fired_transition.startswith("TakeLeft") for step in trace)


def test_safe_token_game_does_not_deadlock_in_trace() -> None:
    trace = dining.run_token_game(safe=True, steps=10, seed=7)

    assert len(trace) == 10
    assert not trace[-1].deadlocked


def test_deadlock_experiment_distinguishes_unsafe_and_safe_models() -> None:
    unsafe = dining.run_deadlock_experiment(safe=False, runs=20, seed=100)
    safe = dining.run_deadlock_experiment(safe=True, runs=20, seed=100)

    assert unsafe.deadlock_count > 0
    assert safe.deadlock_count == 0
    assert safe.success_count == 20
