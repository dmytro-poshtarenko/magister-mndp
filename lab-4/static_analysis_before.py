"""Problematic code intentionally used for static-analysis diagnostics."""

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
    """Contain type mistakes that a strict analyzer should catch."""
    age = find_user_age(user_id)
    age_with_bonus = add_bonus(age)
    return "age=" + age_with_bonus


def average(values: list[int]) -> float:
    """Contain another bug: empty lists return None implicitly."""
    if values:
        return sum(values) / len(values)
    return None
