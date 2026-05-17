"""Threats to validity for Lab 11 concept task."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ValidityThreat:
    """One identified threat and mitigation action."""

    category: str
    threat: str
    possible_impact: str
    mitigation: str


SCENARIO = (
    "Comparison of Java and Python development speed with 10 second-year students. "
    "The observed result says that Python was faster."
)


def threats_to_validity() -> list[ValidityThreat]:
    """Return structured threats for the Java vs Python experiment."""
    return [
        ValidityThreat(
            category="Construct Validity",
            threat="Development speed is measured only as initial coding time.",
            possible_impact=(
                "The metric ignores debugging, test writing, code quality, maintainability, "
                "and the time needed to fix defects."
            ),
            mitigation=(
                "Use a combined metric: implementation time, debugging time, number of defects, "
                "test coverage, and expert code review."
            ),
        ),
        ValidityThreat(
            category="Internal Validity",
            threat="Students may have different prior experience with Java and Python.",
            possible_impact=(
                "The observed difference can be caused by participant background rather than "
                "the programming language itself."
            ),
            mitigation=(
                "Measure prior experience, balance groups, randomize task order, and use "
                "a within-subject design with counterbalancing."
            ),
        ),
        ValidityThreat(
            category="Internal Validity",
            threat="Tasks for both languages may not be equivalent in difficulty.",
            possible_impact=(
                "One language may appear faster because its task variant was simpler or had "
                "more familiar library support."
            ),
            mitigation=(
                "Prepare equivalent tasks, pilot them before the experiment, and rotate task "
                "assignments between participants."
            ),
        ),
        ValidityThreat(
            category="External Validity",
            threat="The sample includes only 10 second-year students.",
            possible_impact=(
                "The result may not generalize to senior developers, industrial codebases, "
                "team development, or long-term maintenance."
            ),
            mitigation=(
                "Increase sample size, include professional developers, use several task types, "
                "and repeat the study in realistic project conditions."
            ),
        ),
    ]


def main() -> None:
    print(SCENARIO)
    for item in threats_to_validity():
        print(f"{item.category}: {item.threat}")


if __name__ == "__main__":
    main()
