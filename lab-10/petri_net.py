"""Small Petri net implementation for Lab 10."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Transition:
    """Petri net transition with weighted input and output arcs."""

    name: str
    inputs: dict[str, int]
    outputs: dict[str, int]


class PetriNet:
    """Executable Petri net with integer token markings."""

    def __init__(self, places: dict[str, int] | None = None) -> None:
        self.places: dict[str, int] = dict(places or {})
        self.transitions: dict[str, Transition] = {}

    def copy(self) -> Self:
        """Return a copy preserving current marking and transitions."""
        clone = type(self)(self.places)
        clone.transitions = dict(self.transitions)
        return clone

    def add_place(self, name: str, tokens: int = 0) -> None:
        """Add a place with an initial number of tokens."""
        if tokens < 0:
            raise ValueError("tokens must be non-negative")
        self.places[name] = tokens

    def add_transition(
        self,
        name: str,
        inputs: dict[str, int],
        outputs: dict[str, int],
    ) -> None:
        """Add a transition and all missing places referenced by its arcs."""
        for place, weight in inputs.items() | outputs.items():
            if weight <= 0:
                raise ValueError("arc weights must be positive")
            self.places.setdefault(place, 0)
        self.transitions[name] = Transition(name, dict(inputs), dict(outputs))

    def is_enabled(self, transition_name: str) -> bool:
        """Return True if transition has enough tokens in all input places."""
        transition = self.transitions[transition_name]
        return all(
            self.places.get(place, 0) >= weight
            for place, weight in transition.inputs.items()
        )

    def enabled_transitions(self) -> list[str]:
        """Return currently enabled transition names in insertion order."""
        return [name for name in self.transitions if self.is_enabled(name)]

    def fire(self, transition_name: str) -> None:
        """Fire an enabled transition."""
        if not self.is_enabled(transition_name):
            raise ValueError(f"transition is not enabled: {transition_name}")
        transition = self.transitions[transition_name]
        for place, weight in transition.inputs.items():
            self.places[place] -= weight
        for place, weight in transition.outputs.items():
            self.places[place] = self.places.get(place, 0) + weight

    def is_deadlocked(self) -> bool:
        """Return True when no transition can fire."""
        return not self.enabled_transitions()

    def incidence_matrix(self) -> list[dict[str, int | str]]:
        """Return transition incidence rows: output weight minus input weight."""
        places = sorted(self.places)
        rows: list[dict[str, int | str]] = []
        for transition in self.transitions.values():
            row: dict[str, int | str] = {"transition": transition.name}
            for place in places:
                row[place] = transition.outputs.get(place, 0) - transition.inputs.get(place, 0)
            rows.append(row)
        return rows

    def marking_snapshot(self) -> dict[str, int]:
        """Return a deterministic marking snapshot."""
        return {place: self.places[place] for place in sorted(self.places)}


def main() -> None:
    net = PetriNet({"Producer_Ready": 1, "Buffer_Empty": 3, "Buffer_Full": 0})
    net.add_transition(
        "Produce",
        {"Producer_Ready": 1, "Buffer_Empty": 1},
        {"Producer_Ready": 1, "Buffer_Full": 1},
    )
    print(f"enabled: {net.enabled_transitions()}")
    net.fire("Produce")
    print(f"marking: {net.marking_snapshot()}")


if __name__ == "__main__":
    main()
