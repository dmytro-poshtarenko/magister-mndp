from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lab5_genetic_password",
    ROOT / "lab-5" / "genetic_password.py",
)
assert SPEC is not None and SPEC.loader is not None
genetic = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = genetic
SPEC.loader.exec_module(genetic)


def test_fitness_counts_matching_genes() -> None:
    assert genetic.fitness("HELXO", "HELLO") == 4


def test_crossover_keeps_target_length() -> None:
    child = genetic.crossover(genetic.random.Random(1), "ABCDE", "VWXYZ")
    assert len(child) == 5
    assert child != "ABCDE"


def test_evolution_solves_short_target_with_seed() -> None:
    result = genetic.evolve_password(
        "HELLO",
        mutation_rate=0.20,
        population_size=160,
        elite_size=20,
        max_generations=250,
        seed=7,
    )
    assert result.solved
    assert result.fitness_history[-1] == len(result.target)
    assert result.generations <= 250


def test_mutation_experiment_returns_all_rates() -> None:
    results = genetic.run_mutation_experiment("HELLO", mutation_rates=(0.02, 0.10, 0.35))
    assert [result.mutation_rate for result in results] == [0.02, 0.10, 0.35]
    assert all(result.fitness_history for result in results)
