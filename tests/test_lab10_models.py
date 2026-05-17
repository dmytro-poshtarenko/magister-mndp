from __future__ import annotations

import csv
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


c4_model = load_module("lab10_c4_model", "lab-10/c4_model.py")


def test_c4_model_contains_three_required_levels() -> None:
    levels = c4_model.all_levels()

    assert [level.name for level in levels] == ["Context", "Containers", "Components"]
    assert all(level.elements for level in levels)
    assert all(level.relations for level in levels)


def test_c4_bottlenecks_include_research_directions() -> None:
    bottlenecks = c4_model.bottlenecks()

    assert len(bottlenecks) >= 4
    assert all(item.component and item.risk and item.research_direction for item in bottlenecks)


def test_generated_lab10_required_assets_exist() -> None:
    output_dir = ROOT / "lab-10" / "outputs"
    required_files = [
        "lab10_c4_context.png",
        "lab10_c4_containers.png",
        "lab10_c4_components.png",
        "lab10_petri_unsafe.png",
        "lab10_petri_safe.png",
        "lab10_incidence_unsafe.csv",
        "lab10_incidence_safe.csv",
        "lab10_token_trace_unsafe.csv",
        "lab10_deadlock_experiment.csv",
    ]

    for file_name in required_files:
        file_path = output_dir / file_name
        assert file_path.exists()
        assert file_path.stat().st_size > 0


def test_deadlock_experiment_csv_has_expected_summary() -> None:
    csv_path = ROOT / "lab-10" / "outputs" / "lab10_deadlock_experiment.csv"

    with csv_path.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    by_model = {row["model_name"]: row for row in rows}
    assert by_model["unsafe"]["runs"] == "100"
    assert by_model["safe_waiter"]["deadlock_count"] == "0"
