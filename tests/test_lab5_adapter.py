from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lab5_adapter_pattern",
    ROOT / "lab-5" / "adapter_pattern.py",
)
assert SPEC is not None and SPEC.loader is not None
adapter = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = adapter
SPEC.loader.exec_module(adapter)


def test_adapter_converts_incompatible_interface() -> None:
    plug = adapter.AmericanPlug("laptop")
    power_adapter = adapter.PowerAdapter(plug)

    assert "adapted 230V" in power_adapter.provide_230v()
    assert "110V power for laptop" in power_adapter.provide_230v()


def test_client_depends_on_target_interface() -> None:
    plug = adapter.AmericanPlug("laptop")
    charger = adapter.LaptopCharger(adapter.PowerAdapter(plug))

    assert charger.charge() == "Laptop charging with adapted 230V from (110V power for laptop)"


def test_analogy_mapping_documents_roles() -> None:
    mapping = dict(adapter.analogy_mapping())

    assert mapping["American plug"] == "AmericanPlug adaptee"
    assert mapping["Travel power adapter"] == "PowerAdapter adapter"
