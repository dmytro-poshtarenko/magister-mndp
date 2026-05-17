"""Adapter pattern example based on the power plug analogy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class EuropeanSocket(Protocol):
    """Target interface: a client expects a European 230V socket."""

    def provide_230v(self) -> str:
        """Return power in the format expected by the client."""


@dataclass(frozen=True)
class AmericanPlug:
    """Adaptee: a real-world analogue is a US plug with 110V output."""

    device_name: str

    def provide_110v(self) -> str:
        """Return power through an incompatible interface."""
        return f"110V power for {self.device_name}"


@dataclass(frozen=True)
class PowerAdapter:
    """Adapter: real-world analogue is a travel adapter between socket standards."""

    plug: AmericanPlug

    def provide_230v(self) -> str:
        """Convert the adaptee interface to the target interface."""
        original_power = self.plug.provide_110v()
        return f"adapted 230V from ({original_power})"


@dataclass(frozen=True)
class LaptopCharger:
    """Client: depends only on the target EuropeanSocket interface."""

    socket: EuropeanSocket

    def charge(self) -> str:
        """Charge through any object that satisfies the expected interface."""
        return f"Laptop charging with {self.socket.provide_230v()}"


def demo_adapter() -> str:
    """Demonstrate that an incompatible plug works through the adapter."""
    american_plug = AmericanPlug("laptop")
    adapter = PowerAdapter(american_plug)
    charger = LaptopCharger(adapter)
    return charger.charge()


def analogy_mapping() -> list[tuple[str, str]]:
    """Return the required mapping between real analogues and code elements."""
    return [
        ("European wall socket", "EuropeanSocket target interface"),
        ("American plug", "AmericanPlug adaptee"),
        ("Travel power adapter", "PowerAdapter adapter"),
        ("Laptop charger", "LaptopCharger client"),
        ("Voltage/interface conversion", "provide_230v wraps provide_110v"),
    ]


def main() -> None:
    print(demo_adapter())


if __name__ == "__main__":
    main()
