from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lab8_msr_analysis",
    ROOT / "lab-8" / "msr_analysis.py",
)
assert SPEC is not None and SPEC.loader is not None
msr = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = msr
SPEC.loader.exec_module(msr)


def test_parse_git_log_reads_commit_records() -> None:
    records = msr.parse_git_log(msr.SAMPLE_GIT_LOG)

    assert len(records) == 5
    assert records[0].author == "Alice Example"
    assert records[0].weekday == "Monday"


def test_top_contributors_are_sorted_by_count() -> None:
    records = msr.parse_git_log(msr.SAMPLE_GIT_LOG)
    top = msr.top_contributors(records, limit=2)

    assert top == [("Alice Example", 2), ("Bob Example", 2)]


def test_weekday_activity_contains_all_weekdays() -> None:
    records = msr.parse_git_log(msr.SAMPLE_GIT_LOG)
    activity = msr.weekday_activity(records)

    assert [weekday for weekday, _count in activity] == list(msr.WEEKDAY_ORDER)
    assert sum(count for _weekday, count in activity) == len(records)


def test_analyze_records_returns_summary() -> None:
    records = msr.parse_git_log(msr.SAMPLE_GIT_LOG)
    summary = msr.analyze_records(records, data_source="test")

    assert summary.repository == msr.REPO_NAME
    assert summary.commit_count == 5
    assert summary.data_source == "test"
