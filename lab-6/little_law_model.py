"""Theoretical Little's law model for Lab 6."""

from __future__ import annotations

from dataclasses import dataclass

DEFAULT_ARRIVAL_RATE = 50.0
DEFAULT_RESPONSE_TIME = 0.2


@dataclass(frozen=True)
class LittleLawModel:
    """A stable service system described by Little's law."""

    arrival_rate: float
    response_time: float

    def __post_init__(self) -> None:
        if self.arrival_rate <= 0:
            raise ValueError("arrival_rate must be positive")
        if self.response_time <= 0:
            raise ValueError("response_time must be positive")

    @property
    def expected_requests(self) -> float:
        """Return L = lambda * W."""
        return self.arrival_rate * self.response_time


def default_little_law_model() -> LittleLawModel:
    """Return the theoretical parameters from the laboratory assignment."""
    return LittleLawModel(
        arrival_rate=DEFAULT_ARRIVAL_RATE,
        response_time=DEFAULT_RESPONSE_TIME,
    )


def main() -> None:
    model = default_little_law_model()
    print(f"lambda={model.arrival_rate:.2f} requests/s")
    print(f"W={model.response_time:.3f} s")
    print(f"L_theory={model.expected_requests:.2f} active requests")


if __name__ == "__main__":
    main()
