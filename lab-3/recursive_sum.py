"""Recursive algorithm used for mathematical induction proof."""

from __future__ import annotations


def recursive_sum(n: int) -> int:
    """Return 1 + 2 + ... + n using a recursive definition."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 0
    return n + recursive_sum(n - 1)


def triangular_number(n: int) -> int:
    """Return the closed-form triangular number for n."""
    if n < 0:
        raise ValueError("n must be non-negative")
    return n * (n + 1) // 2


def main() -> None:
    for n in range(0, 11):
        print(f"n={n}, recursive_sum={recursive_sum(n)}, formula={triangular_number(n)}")


if __name__ == "__main__":
    main()
