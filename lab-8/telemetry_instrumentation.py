"""Decorator-based runtime telemetry for Lab 8."""

from __future__ import annotations

import functools
import hashlib
import json
import time
import tracemalloc
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])
SENSITIVE_KEYS = {"email", "phone", "name", "user_id", "token", "password"}


@dataclass(frozen=True)
class TelemetryConfig:
    """Telemetry output configuration."""

    log_path: Path


def anonymize_value(key: str, value: object) -> object:
    """Anonymize sensitive values while preserving non-sensitive context."""
    if key.casefold() in SENSITIVE_KEYS:
        digest = hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:12]
        return f"sha256:{digest}"
    if isinstance(value, str) and "@" in value:
        digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]
        return f"sha256:{digest}"
    return value


def anonymize_inputs(args: tuple[object, ...], kwargs: dict[str, object]) -> dict[str, object]:
    """Return anonymized arguments suitable for structured logs."""
    return {
        "args_count": len(args),
        "kwargs": {key: anonymize_value(key, value) for key, value in kwargs.items()},
    }


def append_jsonl(path: Path, record: dict[str, object]) -> None:
    """Append one JSON object to a JSON Lines file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def telemetry(config: TelemetryConfig) -> Callable[[F], F]:
    """Measure execution time, peak memory, anonymized inputs, and status."""

    def decorator(function: F) -> F:
        @functools.wraps(function)
        def wrapper(*args: object, **kwargs: object) -> object:
            started_at = time.time()
            tracemalloc.start()
            status = "success"
            error_type = ""
            try:
                return function(*args, **kwargs)
            except Exception as error:
                status = "error"
                error_type = type(error).__name__
                raise
            finally:
                current_memory, peak_memory = tracemalloc.get_traced_memory()
                tracemalloc.stop()
                finished_at = time.time()
                append_jsonl(
                    config.log_path,
                    {
                        "function": function.__name__,
                        "timestamp": started_at,
                        "duration_ms": round((finished_at - started_at) * 1000, 3),
                        "memory_current_bytes": current_memory,
                        "memory_peak_bytes": peak_memory,
                        "inputs": anonymize_inputs(args, kwargs),
                        "status": status,
                        "error_type": error_type,
                    },
                )

        return wrapper  # type: ignore[return-value]

    return decorator


def search_items(query: str, *, user_id: str, limit: int = 5) -> list[str]:
    """Small console-service operation used for telemetry demonstration."""
    catalog = ["api guide", "testing guide", "release checklist", "review policy"]
    return [item for item in catalog if query.casefold() in item.casefold()][:limit]


def process_order(order_id: str, *, email: str, amount: float) -> dict[str, object]:
    """Small operation with sensitive input fields."""
    if amount <= 0:
        raise ValueError("amount must be positive")
    return {"order_id": order_id, "status": "processed", "amount": amount, "email": email}


def run_demo(log_path: Path) -> None:
    """Generate a small JSON Lines telemetry log."""
    config = TelemetryConfig(log_path=log_path)
    instrumented_search = telemetry(config)(search_items)
    instrumented_order = telemetry(config)(process_order)

    instrumented_search("guide", user_id="user-42", limit=3)
    instrumented_order("ORD-1001", email="buyer@example.com", amount=250.0)


def main() -> None:
    log_path = Path("lab-8/outputs/lab8_telemetry.jsonl")
    if log_path.exists():
        log_path.unlink()
    run_demo(log_path)
    print(f"telemetry records written: {log_path}")


if __name__ == "__main__":
    main()
