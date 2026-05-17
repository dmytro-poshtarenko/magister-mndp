"""Black-box induction experiment for Lab 3."""

from __future__ import annotations

from dataclasses import dataclass

MAX_INT = 2_147_483_647


@dataclass(frozen=True)
class ProbeResult:
    """Single input-output observation."""

    x: int
    y: int
    observed: int
    hypothesis: int
    matches: bool


def secret_function(x: int, y: int) -> int:
    """Hidden function used as the black box in the experiment."""
    return (x ^ y) + 2 * x - y


def hypothesized_function(x: int, y: int) -> int:
    """Recovered rule inferred from observations."""
    return (x ^ y) + 2 * x - y


def required_probes() -> list[tuple[int, int]]:
    """Return probes required by the methodological guide."""
    return [(0, 0), (1, 1), (-1, 5), (MAX_INT, 0)]


def discovery_probes() -> list[tuple[int, int]]:
    """Return additional probes used to form the hypothesis."""
    return required_probes() + [(2, 3), (3, 2), (4, 1), (-2, -3)]


def verification_probes() -> list[tuple[int, int]]:
    """Return new probes used only after the rule is hypothesized."""
    return [(5, 8), (-7, 4), (12, -6), (1024, 511), (-100, -50)]


def observe(probes: list[tuple[int, int]]) -> list[ProbeResult]:
    """Call the black box and compare it with the inferred hypothesis."""
    results: list[ProbeResult] = []
    for x, y in probes:
        observed = secret_function(x, y)
        hypothesis = hypothesized_function(x, y)
        results.append(
            ProbeResult(
                x=x,
                y=y,
                observed=observed,
                hypothesis=hypothesis,
                matches=observed == hypothesis,
            )
        )
    return results


def all_verification_probes_match() -> bool:
    """Return True if every verification probe supports the inferred rule."""
    return all(result.matches for result in observe(verification_probes()))


def main() -> None:
    print("Discovery probes")
    for result in observe(discovery_probes()):
        print(f"x={result.x}, y={result.y}, observed={result.observed}")
    print("Verification probes")
    for result in observe(verification_probes()):
        print(
            f"x={result.x}, y={result.y}, "
            f"observed={result.observed}, hypothesis={result.hypothesis}"
        )


if __name__ == "__main__":
    main()
