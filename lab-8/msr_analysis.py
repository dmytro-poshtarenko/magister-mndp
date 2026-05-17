"""Mining Software Repositories analysis for Lab 8."""

from __future__ import annotations

import subprocess
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

REPO_URL = "https://github.com/psf/requests.git"
REPO_NAME = "psf/requests"
WEEKDAY_ORDER = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")

SAMPLE_GIT_LOG = """\
Alice Example\x1falice@example.com\x1f2024-01-01T10:00:00+00:00
Bob Example\x1fbob@example.com\x1f2024-01-02T11:00:00+00:00
Alice Example\x1falice@example.com\x1f2024-01-03T12:00:00+00:00
Carol Example\x1fcarol@example.com\x1f2024-01-06T15:30:00+00:00
Bob Example\x1fbob@example.com\x1f2024-01-07T16:45:00+00:00
"""


@dataclass(frozen=True)
class CommitRecord:
    """One parsed commit metadata record."""

    author: str
    email: str
    committed_at: datetime

    @property
    def weekday(self) -> str:
        return self.committed_at.strftime("%A")


@dataclass(frozen=True)
class MsrSummary:
    """Aggregated MSR metrics."""

    repository: str
    commit_count: int
    top_contributors: list[tuple[str, int]]
    weekday_activity: list[tuple[str, int]]
    data_source: str


def ensure_repository(cache_dir: Path) -> Path | None:
    """Clone or update a public repository cache without requiring a GitHub token."""
    repo_dir = cache_dir / "requests"
    if (repo_dir / ".git").exists():
        subprocess.run(
            ["git", "-C", str(repo_dir), "fetch", "--depth", "250", "origin"],
            capture_output=True,
            text=True,
            check=False,
            timeout=45,
        )
        return repo_dir

    cache_dir.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(
        ["git", "clone", "--depth", "250", REPO_URL, str(repo_dir)],
        capture_output=True,
        text=True,
        check=False,
        timeout=90,
    )
    if completed.returncode == 0:
        return repo_dir
    return None


def read_git_log(repo_dir: Path, limit: int = 250) -> str:
    """Read commit metadata from a repository through git log."""
    completed = subprocess.run(
        [
            "git",
            "-C",
            str(repo_dir),
            "log",
            f"-n{limit}",
            "--date=iso-strict",
            "--pretty=format:%an%x1f%ae%x1f%ad",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "git log failed")
    return completed.stdout


def parse_git_log(raw_log: str) -> list[CommitRecord]:
    """Parse git log output with unit separators."""
    records: list[CommitRecord] = []
    for line in raw_log.splitlines():
        if not line.strip():
            continue
        author, email, committed_at = line.split("\x1f")
        records.append(
            CommitRecord(
                author=author,
                email=email,
                committed_at=datetime.fromisoformat(committed_at),
            )
        )
    return records


def top_contributors(records: list[CommitRecord], limit: int = 5) -> list[tuple[str, int]]:
    """Return top contributors by commit count."""
    return Counter(record.author for record in records).most_common(limit)


def weekday_activity(records: list[CommitRecord]) -> list[tuple[str, int]]:
    """Return commit activity by weekday in calendar order."""
    counts = Counter(record.weekday for record in records)
    return [(weekday, counts.get(weekday, 0)) for weekday in WEEKDAY_ORDER]


def analyze_records(
    records: list[CommitRecord],
    *,
    repository: str = REPO_NAME,
    data_source: str = "git log",
) -> MsrSummary:
    """Aggregate commit records into report metrics."""
    return MsrSummary(
        repository=repository,
        commit_count=len(records),
        top_contributors=top_contributors(records),
        weekday_activity=weekday_activity(records),
        data_source=data_source,
    )


def analyze_repository(
    cache_dir: Path,
    *,
    limit: int = 250,
) -> tuple[MsrSummary, list[CommitRecord]]:
    """Analyze a public repository; fall back to a small built-in sample if offline."""
    repo_dir = ensure_repository(cache_dir)
    if repo_dir is None:
        records = parse_git_log(SAMPLE_GIT_LOG)
        return analyze_records(records, data_source="offline sample"), records

    try:
        records = parse_git_log(read_git_log(repo_dir, limit=limit))
    except RuntimeError:
        records = parse_git_log(SAMPLE_GIT_LOG)
        return analyze_records(records, data_source="offline sample"), records
    return analyze_records(records), records


def main() -> None:
    summary, _records = analyze_repository(Path("lab-8/outputs/repo-cache"))
    print(f"Repository: {summary.repository}")
    print(f"Data source: {summary.data_source}")
    print(f"Commit count: {summary.commit_count}")
    print("Top contributors:")
    for author, count in summary.top_contributors:
        print(f"- {author}: {count}")


if __name__ == "__main__":
    main()
