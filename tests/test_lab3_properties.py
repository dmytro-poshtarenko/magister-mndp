"""Property-based tests for Lab 3 RLE implementation."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from hypothesis import given
from hypothesis import strategies as st

_MODULE_PATH = Path(__file__).resolve().parents[1] / "lab-3" / "rle.py"
_SPEC = importlib.util.spec_from_file_location("lab3_rle_properties", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
rle = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = rle
_SPEC.loader.exec_module(rle)


@given(st.text())
def test_decode_inverts_encode(text: str) -> None:
    assert rle.rle_decode(rle.rle_encode(text)) == text


@given(st.text())
def test_all_run_counts_are_positive(text: str) -> None:
    assert all(count > 0 for _, count in rle.rle_encode(text))


@given(st.text())
def test_encoded_counts_sum_to_original_length(text: str) -> None:
    encoded = rle.rle_encode(text)
    assert rle.encoded_total_count(encoded) == len(text)


@given(st.text(min_size=1))
def test_number_of_runs_does_not_exceed_original_length(text: str) -> None:
    assert rle.encoded_symbol_count(rle.rle_encode(text)) <= len(text)


@given(st.text())
def test_encode_decode_encode_is_stable(text: str) -> None:
    encoded = rle.rle_encode(text)
    assert rle.rle_encode(rle.rle_decode(encoded)) == encoded
