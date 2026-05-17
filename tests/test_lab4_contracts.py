"""Tests for Lab 4 Hoare swap and Design by Contract artefacts."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import icontract
import pytest

_REPO = Path(__file__).resolve().parents[1]


def _load_module(name: str, relative_path: str):
    path = _REPO / relative_path
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


swap = _load_module("lab4_hoare_swap", "lab-4/hoare_swap.py")
contracts = _load_module("lab4_bank_account_contracts", "lab-4/bank_account_contracts.py")


@pytest.mark.parametrize(("x", "y"), [(1, 2), ("A", "B"), (-5, 9)])
def test_swap_values_returns_reversed_pair(x, y) -> None:
    assert swap.swap_values(x, y) == (y, x)


def test_hoare_proof_finishes_with_expected_postcondition() -> None:
    assert swap.hoare_swap_steps()[-1].assertion == "{x = B ∧ y = A}"


def test_bank_account_valid_operations_update_balance() -> None:
    account = contracts.BankAccount("Alice", 100.0)
    account.deposit(50.0)
    account.withdraw(25.0)
    assert account.balance == 125.0


def test_bank_account_rejects_negative_deposit() -> None:
    account = contracts.BankAccount("Bob", 100.0)
    with pytest.raises(icontract.ViolationError):
        account.deposit(-50.0)


def test_bank_account_rejects_overdraft_limit_violation() -> None:
    account = contracts.BankAccount("Carol", 100.0)
    with pytest.raises(icontract.ViolationError):
        account.withdraw(250.0)


def test_bank_account_invariant_is_enforced() -> None:
    account = contracts.BankAccount("Dave", 10.0)
    with pytest.raises(icontract.ViolationError):
        account.corrupt_balance_for_demo(-150.0)
