"""Corrected version of the static-analysis example."""

from __future__ import annotations


def find_user_age(user_id: int) -> int | None:
    """Return a user age or None when the user is unknown."""
    if user_id == 1:
        return 20
    return None


def add_bonus(age: int) -> int:
    """Return age with a small numerical bonus."""
    return age + 5


def format_user_label(user_id: int) -> str:
    """Return a safe text label for a known or unknown user."""
    age = find_user_age(user_id)
    if age is None:
        return "age=unknown"
    age_with_bonus = add_bonus(age)
    return "age=" + str(age_with_bonus)


def average(values: list[int]) -> float:
    """Return an arithmetic mean; empty input has a defined neutral result."""
    if not values:
        return 0.0
    return sum(values) / len(values)
