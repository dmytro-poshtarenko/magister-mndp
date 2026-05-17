"""Hoare-logic illustration for the swap command sequence."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HoareStep:
    """One proof step for the swap fragment."""

    command: str
    assertion: str
    explanation: str


def swap_values[T](x: T, y: T) -> tuple[T, T]:
    """Swap two values using an explicit temporary variable."""
    t = x
    x = y
    y = t
    return x, y


def hoare_swap_steps() -> list[HoareStep]:
    """Return a deductive proof trace for the Swap variant."""
    return [
        HoareStep(
            command="Before execution",
            assertion="{x = A ∧ y = B}",
            explanation="Initial precondition fixes the symbolic original values.",
        ),
        HoareStep(
            command="t = x",
            assertion="{t = A ∧ x = A ∧ y = B}",
            explanation="Assignment axiom: t receives the old value of x.",
        ),
        HoareStep(
            command="x = y",
            assertion="{t = A ∧ x = B ∧ y = B}",
            explanation="x receives the old value of y, while t still stores A.",
        ),
        HoareStep(
            command="y = t",
            assertion="{t = A ∧ x = B ∧ y = A}",
            explanation="y receives the saved value from t.",
        ),
        HoareStep(
            command="After execution",
            assertion="{x = B ∧ y = A}",
            explanation="The temporary variable can be ignored; the postcondition holds.",
        ),
    ]


def main() -> None:
    for step in hoare_swap_steps():
        print(f"{step.command}: {step.assertion} — {step.explanation}")


if __name__ == "__main__":
    main()
