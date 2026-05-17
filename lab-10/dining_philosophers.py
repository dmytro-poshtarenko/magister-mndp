"""Dining Philosophers Petri net models for Lab 10."""

from __future__ import annotations

import random
from dataclasses import dataclass

from petri_net import PetriNet

PHILOSOPHER_COUNT = 5


@dataclass(frozen=True)
class TraceStep:
    """One token-game trace step."""

    step: int
    fired_transition: str
    enabled_before: list[str]
    marking_after: dict[str, int]
    deadlocked: bool


@dataclass(frozen=True)
class ExperimentSummary:
    """Summary of repeated stochastic simulations."""

    model_name: str
    runs: int
    deadlock_count: int
    success_count: int
    deadlock_probability: float


def left_fork(index: int) -> str:
    return f"Fork_{index}"


def right_fork(index: int, philosophers: int = PHILOSOPHER_COUNT) -> str:
    return f"Fork_{(index + 1) % philosophers}"


def build_dining_philosophers(*, safe: bool, philosophers: int = PHILOSOPHER_COUNT) -> PetriNet:
    """Build unsafe or waiter-safe Dining Philosophers Petri net."""
    net = PetriNet()
    for index in range(philosophers):
        net.add_place(f"Thinking_{index}", 1)
        net.add_place(f"HasLeftFork_{index}", 0)
        net.add_place(f"Eating_{index}", 0)
        net.add_place(left_fork(index), 1)
    if safe:
        net.add_place("Waiter", philosophers - 1)

    for index in range(philosophers):
        take_left_inputs = {f"Thinking_{index}": 1, left_fork(index): 1}
        take_left_outputs = {f"HasLeftFork_{index}": 1}
        if safe:
            take_left_inputs["Waiter"] = 1
        net.add_transition(f"TakeLeft_{index}", take_left_inputs, take_left_outputs)
        net.add_transition(
            f"TakeRight_{index}",
            {f"HasLeftFork_{index}": 1, right_fork(index, philosophers): 1},
            {f"Eating_{index}": 1},
        )
        put_outputs = {
            f"Thinking_{index}": 1,
            left_fork(index): 1,
            right_fork(index, philosophers): 1,
        }
        if safe:
            put_outputs["Waiter"] = 1
        net.add_transition(f"PutForks_{index}", {f"Eating_{index}": 1}, put_outputs)
    return net


def forced_deadlock_trace(philosophers: int = PHILOSOPHER_COUNT) -> list[TraceStep]:
    """Force the classic unsafe deadlock where everybody takes one fork."""
    net = build_dining_philosophers(safe=False, philosophers=philosophers)
    trace: list[TraceStep] = []
    for index in range(philosophers):
        transition = f"TakeLeft_{index}"
        enabled = net.enabled_transitions()
        net.fire(transition)
        trace.append(
            TraceStep(
                step=index + 1,
                fired_transition=transition,
                enabled_before=enabled,
                marking_after=net.marking_snapshot(),
                deadlocked=net.is_deadlocked(),
            )
        )
    return trace


def choose_transition(rng: random.Random, enabled: list[str], prefer_left: bool) -> str:
    """Choose a transition, optionally biasing unsafe simulation toward left forks."""
    if prefer_left:
        left_transitions = [name for name in enabled if name.startswith("TakeLeft")]
        if left_transitions and rng.random() < 0.75:
            return rng.choice(left_transitions)
    return rng.choice(enabled)


def run_token_game(
    *,
    safe: bool,
    steps: int = 10,
    seed: int = 42,
    prefer_left: bool = False,
) -> list[TraceStep]:
    """Run a stochastic token game for a fixed number of steps or until deadlock."""
    rng = random.Random(seed)
    net = build_dining_philosophers(safe=safe)
    trace: list[TraceStep] = []
    for step in range(1, steps + 1):
        enabled = net.enabled_transitions()
        if not enabled:
            break
        transition = choose_transition(rng, enabled, prefer_left)
        net.fire(transition)
        trace.append(
            TraceStep(
                step=step,
                fired_transition=transition,
                enabled_before=enabled,
                marking_after=net.marking_snapshot(),
                deadlocked=net.is_deadlocked(),
            )
        )
        if net.is_deadlocked():
            break
    return trace


def run_deadlock_experiment(
    *,
    safe: bool,
    runs: int = 100,
    max_steps: int = 25,
    seed: int = 2026,
) -> ExperimentSummary:
    """Run repeated stochastic simulations and calculate deadlock probability."""
    deadlocks = 0
    for run_index in range(runs):
        trace = run_token_game(
            safe=safe,
            steps=max_steps,
            seed=seed + run_index,
            prefer_left=not safe,
        )
        if trace and trace[-1].deadlocked:
            deadlocks += 1
    return ExperimentSummary(
        model_name="safe_waiter" if safe else "unsafe",
        runs=runs,
        deadlock_count=deadlocks,
        success_count=runs - deadlocks,
        deadlock_probability=deadlocks / runs,
    )


def main() -> None:
    unsafe = run_deadlock_experiment(safe=False)
    safe = run_deadlock_experiment(safe=True)
    print(f"Unsafe deadlock probability: {unsafe.deadlock_probability:.2f}")
    print(f"Safe deadlock probability: {safe.deadlock_probability:.2f}")


if __name__ == "__main__":
    main()
