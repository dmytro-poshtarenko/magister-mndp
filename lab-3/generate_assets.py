"""Generate text and table artefacts for Lab 3 report."""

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


def write_black_box_tables(repo: Path, out_dir: Path) -> None:
    black_box = _load_module("lab3_black_box_assets", repo / "lab-3" / "black_box_induction.py")
    discovery = black_box.observe(black_box.discovery_probes())
    verification = black_box.observe(black_box.verification_probes())

    write_csv(
        out_dir / "black_box_observations.csv",
        ["x", "y", "observed"],
        ((item.x, item.y, item.observed) for item in discovery),
    )
    write_csv(
        out_dir / "black_box_verification.csv",
        ["x", "y", "observed", "hypothesis", "matches"],
        (
            (item.x, item.y, item.observed, item.hypothesis, item.matches)
            for item in verification
        ),
    )


def write_rle_tables(repo: Path, out_dir: Path) -> None:
    rle = _load_module("lab3_rle_assets", repo / "lab-3" / "rle.py")
    examples = ["", "AAA", "AB", "AAABCCDDDD", "111223", "Програмування"]
    write_csv(
        out_dir / "rle_examples.csv",
        ["original", "encoded", "decoded", "run_count"],
        (
            (
                example,
                repr(rle.rle_encode(example)),
                rle.rle_decode(rle.rle_encode(example)),
                rle.encoded_symbol_count(rle.rle_encode(example)),
            )
            for example in examples
        ),
    )
    write_csv(
        out_dir / "property_invariants.csv",
        ["invariant", "meaning"],
        [
            ("decode(encode(s)) == s", "The encoded representation preserves data"),
            ("all counts > 0", "Every run has a valid positive length"),
            ("sum(counts) == len(s)", "Runs describe exactly the original length"),
            ("run_count <= len(s)", "A non-empty string cannot have more runs than symbols"),
            ("encode(decode(encoded)) == encoded", "Encoding is stable after decoding"),
        ],
    )


def write_recursive_tables(repo: Path, out_dir: Path) -> None:
    recursive = _load_module("lab3_recursive_assets", repo / "lab-3" / "recursive_sum.py")
    write_csv(
        out_dir / "recursive_sum_examples.csv",
        ["n", "recursive_sum", "closed_form"],
        (
            (n, recursive.recursive_sum(n), recursive.triangular_number(n))
            for n in range(0, 11)
        ),
    )


def main() -> None:
    repo = _repo_root()
    out_dir = repo / "lab-3" / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    write_black_box_tables(repo, out_dir)
    write_rle_tables(repo, out_dir)
    write_recursive_tables(repo, out_dir)
    run_command_to_text(
        [sys.executable, "-m", "pytest", "-q"],
        repo,
        out_dir / "test_results.txt",
    )
    print(f"Wrote Lab 3 artefacts to {out_dir}")


if __name__ == "__main__":
    main()
