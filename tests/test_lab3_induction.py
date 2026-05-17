"""Classical tests for Lab 3 induction artefacts."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[1]


def _load_module(name: str, relative_path: str):
    path = _REPO / relative_path
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


black_box = _load_module("lab3_black_box_induction", "lab-3/black_box_induction.py")
rle = _load_module("lab3_rle", "lab-3/rle.py")
recursive = _load_module("lab3_recursive_sum", "lab-3/recursive_sum.py")


def test_required_black_box_probes_are_present() -> None:
    assert black_box.required_probes() == [(0, 0), (1, 1), (-1, 5), (2_147_483_647, 0)]


def test_inductive_hypothesis_matches_new_black_box_probes() -> None:
    assert black_box.all_verification_probes_match()


def test_rle_examples_decode_to_original_text() -> None:
    examples = ["", "AAA", "AB", "AAABCCDDDD", "111223"]
    for example in examples:
        assert rle.rle_decode(rle.rle_encode(example)) == example


def test_recursive_sum_matches_closed_form() -> None:
    for value in range(0, 25):
        assert recursive.recursive_sum(value) == recursive.triangular_number(value)
