"""Monte Carlo simulation for estimating pi."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class PiEstimate:
    """One Monte Carlo pi estimation result."""

    samples: int
    inside_circle: int
    estimate: float
    absolute_error: float
    seed: int


def estimate_pi(samples: int, *, seed: int = 42) -> PiEstimate:
    """Estimate pi using random points in a square with an inscribed circle."""
    if samples <= 0:
        raise ValueError("samples must be positive")
    rng = random.Random(seed)
    inside = 0
    for _ in range(samples):
        x = rng.uniform(-1.0, 1.0)
        y = rng.uniform(-1.0, 1.0)
        if x * x + y * y <= 1.0:
            inside += 1
    estimate = 4.0 * inside / samples
    return PiEstimate(samples, inside, estimate, abs(math.pi - estimate), seed)


def run_pi_experiment(sample_sizes: tuple[int, ...] = (1_000, 10_000, 100_000)) -> list[PiEstimate]:
    """Run reproducible estimates for increasing sample sizes."""
    return [estimate_pi(samples, seed=2026 + index) for index, samples in enumerate(sample_sizes)]


def main() -> None:
    for result in run_pi_experiment():
        print(
            f"N={result.samples}; inside={result.inside_circle}; "
            f"pi={result.estimate:.6f}; error={result.absolute_error:.6f}"
        )


if __name__ == "__main__":
    main()
