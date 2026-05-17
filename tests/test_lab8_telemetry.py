from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lab8_telemetry_instrumentation",
    ROOT / "lab-8" / "telemetry_instrumentation.py",
)
assert SPEC is not None and SPEC.loader is not None
telemetry_module = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = telemetry_module
SPEC.loader.exec_module(telemetry_module)


def test_anonymize_sensitive_inputs() -> None:
    value = telemetry_module.anonymize_value("email", "buyer@example.com")

    assert value.startswith("sha256:")
    assert "buyer@example.com" not in value


def test_telemetry_writes_jsonl_record(tmp_path: Path) -> None:
    log_path = tmp_path / "telemetry.jsonl"
    config = telemetry_module.TelemetryConfig(log_path=log_path)

    @telemetry_module.telemetry(config)
    def add(left: int, right: int, *, email: str) -> int:
        return left + right

    assert add(2, 3, email="buyer@example.com") == 5
    record = json.loads(log_path.read_text(encoding="utf-8").strip())

    assert record["function"] == "add"
    assert record["status"] == "success"
    assert record["duration_ms"] >= 0
    assert record["memory_peak_bytes"] >= 0
    assert record["inputs"]["kwargs"]["email"].startswith("sha256:")


def test_telemetry_logs_error_status(tmp_path: Path) -> None:
    log_path = tmp_path / "telemetry.jsonl"
    config = telemetry_module.TelemetryConfig(log_path=log_path)

    @telemetry_module.telemetry(config)
    def fail() -> None:
        raise ValueError("boom")

    try:
        fail()
    except ValueError:
        pass

    record = json.loads(log_path.read_text(encoding="utf-8").strip())
    assert record["status"] == "error"
    assert record["error_type"] == "ValueError"
