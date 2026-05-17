"""Generate text and table artefacts for Lab 4."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from tools.report_assets import run_command_to_text, write_csv


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_hoare_table(repo: Path, out_dir: Path) -> None:
    swap = _load_module("lab4_hoare_assets", repo / "lab-4" / "hoare_swap.py")
    write_csv(
        out_dir / "hoare_swap_steps.csv",
        ["command", "assertion", "explanation"],
        ((step.command, step.assertion, step.explanation) for step in swap.hoare_swap_steps()),
    )


def write_contract_demo(repo: Path, out_dir: Path) -> None:
    contracts = _load_module(
        "lab4_contract_assets",
        repo / "lab-4" / "bank_account_contracts.py",
    )
    lines = contracts.contract_demo_lines()
    (out_dir / "contract_demo.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_analysis_outputs(repo: Path, out_dir: Path) -> None:
    run_command_to_text(
        [sys.executable, "-m", "mypy", "lab-4/static_analysis_before.py"],
        repo,
        out_dir / "mypy_before.txt",
    )
    run_command_to_text(
        [sys.executable, "-m", "mypy", "lab-4/static_analysis_after.py"],
        repo,
        out_dir / "mypy_after.txt",
    )
    run_command_to_text(
        [sys.executable, "-m", "pytest", "-q"],
        repo,
        out_dir / "test_results.txt",
    )


def main() -> None:
    repo = _repo_root()
    out_dir = repo / "lab-4" / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    write_hoare_table(repo, out_dir)
    write_contract_demo(repo, out_dir)
    write_analysis_outputs(repo, out_dir)
    print(f"Wrote Lab 4 artefacts to {out_dir}")


if __name__ == "__main__":
    main()
