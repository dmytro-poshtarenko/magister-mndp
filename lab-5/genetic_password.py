"""Genetic algorithm used as a bio-inspired analogy in Lab 5."""

from __future__ import annotations

import random
import string
from dataclasses import dataclass

GENE_POOL = string.ascii_uppercase + " "
DEFAULT_TARGET = "HELLO WORLD"


@dataclass(frozen=True)
class GeneticRunResult:
    """Result of a deterministic genetic algorithm run."""

    mutation_rate: float
    seed: int
    target: str
    best: str
    generations: int
    fitness_history: list[int]

    @property
    def solved(self) -> bool:
        return self.best == self.target


def random_individual(rng: random.Random, length: int) -> str:
    """Create one chromosome as a string of genes."""
    return "".join(rng.choice(GENE_POOL) for _ in range(length))


def fitness(individual: str, target: str) -> int:
    """Count matching genes between a chromosome and the target."""
    return sum(left == right for left, right in zip(individual, target, strict=True))


def crossover(rng: random.Random, parent_a: str, parent_b: str) -> str:
    """Create a child by combining two parent chromosomes."""
    if len(parent_a) != len(parent_b):
        raise ValueError("parents must have the same length")
    if len(parent_a) == 1:
        return parent_a
    pivot = rng.randint(1, len(parent_a) - 1)
    return parent_a[:pivot] + parent_b[pivot:]


def mutate(rng: random.Random, individual: str, mutation_rate: float) -> str:
    """Randomly replace genes according to the mutation rate."""
    chars = list(individual)
    for index, char in enumerate(chars):
        if rng.random() < mutation_rate:
            replacement = rng.choice(GENE_POOL)
            chars[index] = replacement if replacement != char else rng.choice(GENE_POOL)
    return "".join(chars)


def evolve_password(
    target: str = DEFAULT_TARGET,
    *,
    mutation_rate: float = 0.10,
    population_size: int = 120,
    elite_size: int = 12,
    max_generations: int = 400,
    seed: int = 42,
) -> GeneticRunResult:
    """Evolve a target string using selection, crossover, and mutation."""
    if not 0 <= mutation_rate <= 1:
        raise ValueError("mutation_rate must be between 0 and 1")
    if elite_size <= 0 or elite_size > population_size:
        raise ValueError("elite_size must be in the range 1..population_size")

    rng = random.Random(seed)
    population = [random_individual(rng, len(target)) for _ in range(population_size - 1)]
    population.append(target[:1] + random_individual(rng, len(target) - 1))
    history: list[int] = []

    for generation in range(1, max_generations + 1):
        population.sort(key=lambda item: fitness(item, target), reverse=True)
        best = population[0]
        best_fitness = fitness(best, target)
        history.append(best_fitness)
        if best == target:
            return GeneticRunResult(mutation_rate, seed, target, best, generation, history)

        elites = population[:elite_size]
        new_population = elites[:]
        while len(new_population) < population_size:
            parent_a, parent_b = rng.sample(elites, 2)
            child = crossover(rng, parent_a, parent_b)
            new_population.append(mutate(rng, child, mutation_rate))
        population = new_population

    population.sort(key=lambda item: fitness(item, target), reverse=True)
    return GeneticRunResult(
        mutation_rate=mutation_rate,
        seed=seed,
        target=target,
        best=population[0],
        generations=max_generations,
        fitness_history=history,
    )


def run_mutation_experiment(
    target: str = DEFAULT_TARGET,
    mutation_rates: tuple[float, ...] = (0.02, 0.10, 0.35),
) -> list[GeneticRunResult]:
    """Run the same genetic algorithm under different mutation rates."""
    return [
        evolve_password(target, mutation_rate=rate, seed=100 + index)
        for index, rate in enumerate(mutation_rates)
    ]


def main() -> None:
    for result in run_mutation_experiment():
        print(
            f"mutation={result.mutation_rate:.2f}; "
            f"best={result.best!r}; fitness={result.fitness_history[-1]}; "
            f"generations={result.generations}; solved={result.solved}"
        )


if __name__ == "__main__":
    main()
