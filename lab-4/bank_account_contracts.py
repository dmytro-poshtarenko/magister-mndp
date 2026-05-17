"""Design by Contract example for Lab 4."""

from __future__ import annotations

from dataclasses import dataclass

import icontract


@icontract.invariant(lambda self: self.balance >= self.overdraft_limit)
@dataclass
class BankAccount:
    """Bank account protected by explicit contracts."""

    owner: str
    balance: float
    overdraft_limit: float = -100.0

    @icontract.require(lambda amount: amount > 0, "deposit amount must be positive")
    @icontract.snapshot(lambda self: self.balance, name="old_balance")
    @icontract.ensure(
        lambda self, amount, OLD: self.balance == OLD.old_balance + amount,
        "balance must increase exactly by deposit amount",
    )
    def deposit(self, amount: float) -> None:
        """Increase balance by a positive amount."""
        self.balance += amount

    @icontract.require(lambda amount: amount > 0, "withdraw amount must be positive")
    @icontract.require(
        lambda self, amount: self.balance - amount >= self.overdraft_limit,
        "withdrawal must respect overdraft limit",
    )
    @icontract.snapshot(lambda self: self.balance, name="old_balance")
    @icontract.ensure(
        lambda self, amount, OLD: self.balance == OLD.old_balance - amount,
        "balance must decrease exactly by withdrawal amount",
    )
    def withdraw(self, amount: float) -> None:
        """Decrease balance by a valid positive amount."""
        self.balance -= amount

    def corrupt_balance_for_demo(self, value: float) -> None:
        """Intentionally violate the invariant for demonstration purposes."""
        self.balance = value


def _run_case(title: str, action) -> str:
    try:
        action()
    except icontract.ViolationError as exc:
        return f"{title}: contract violation captured: {exc.__class__.__name__}"
    return f"{title}: no violation"


def contract_demo_lines() -> list[str]:
    """Return deterministic demonstration lines for contract violations."""
    lines: list[str] = []

    account = BankAccount("Alice", 100.0)
    account.deposit(50.0)
    lines.append(f"Valid deposit: balance={account.balance:.2f}")

    lines.append(
        _run_case(
            "deposit(-50)",
            lambda: BankAccount("Bob", 100.0).deposit(-50.0),
        )
    )
    lines.append(
        _run_case(
            "withdraw(250)",
            lambda: BankAccount("Carol", 100.0).withdraw(250.0),
        )
    )
    lines.append(
        _run_case(
            "invariant violation",
            lambda: BankAccount("Dave", 10.0).corrupt_balance_for_demo(-150.0),
        )
    )
    return lines


def main() -> None:
    for line in contract_demo_lines():
        print(line)


if __name__ == "__main__":
    main()
