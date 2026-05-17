"""Generate required Lab 8 report artefacts."""

from __future__ import annotations

# ruff: noqa: E402, I001

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.figures import activate_headless_matplotlib_backend, default_figure_dpi
from tools.report_assets import write_csv

activate_headless_matplotlib_backend()

import matplotlib.pyplot as plt

from msr_analysis import analyze_repository
from survey_design import (
    RESEARCH_QUESTION,
    leading_question_reviews,
    question_type_counts,
    survey_questions,
)
from telemetry_instrumentation import run_demo

OUTPUTS = Path(__file__).resolve().parent / "outputs"


def run_command_to_text(command: list[str], output_path: Path) -> None:
    """Run a command from the repository root and store its output."""
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
    output_path.write_text(
        "$ " + " ".join(command) + "\n" + completed.stdout + completed.stderr,
        encoding="utf-8",
    )


def save_weekday_activity_chart(weekday_rows: list[tuple[str, int]]) -> Path:
    """Save the required commit-activity histogram."""
    path = OUTPUTS / "lab8_commit_activity_by_weekday.png"
    fig, ax = plt.subplots(figsize=(9, 5))
    weekdays = [weekday for weekday, _count in weekday_rows]
    counts = [count for _weekday, count in weekday_rows]
    ax.bar(weekdays, counts, color="#2e86c1")
    ax.set_title("Commit activity by weekday")
    ax.set_xlabel("Weekday")
    ax.set_ylabel("Commit count")
    ax.grid(True, axis="y", alpha=0.25)
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig.savefig(path, dpi=default_figure_dpi())
    plt.close(fig)
    return path


def main() -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)

    questions = survey_questions()
    leading_reviews = leading_question_reviews()
    summary, _records = analyze_repository(OUTPUTS / "repo-cache")
    telemetry_log = OUTPUTS / "lab8_telemetry.jsonl"
    if telemetry_log.exists():
        telemetry_log.unlink()
    run_demo(telemetry_log)
    save_weekday_activity_chart(summary.weekday_activity)

    write_csv(
        OUTPUTS / "lab8_survey_questions.csv",
        ("identifier", "text", "question_type", "purpose", "scale"),
        (
            (item.identifier, item.text, item.question_type, item.purpose, item.scale)
            for item in questions
        ),
    )
    write_csv(
        OUTPUTS / "lab8_leading_questions.csv",
        ("identifier", "biased_question", "problem", "neutral_question"),
        (
            (item.identifier, item.biased_question, item.problem, item.neutral_question)
            for item in leading_reviews
        ),
    )
    write_csv(
        OUTPUTS / "lab8_msr_top_contributors.csv",
        ("author", "commit_count"),
        summary.top_contributors,
    )
    write_csv(
        OUTPUTS / "lab8_msr_weekday_activity.csv",
        ("weekday", "commit_count"),
        summary.weekday_activity,
    )
    write_csv(
        OUTPUTS / "lab8_msr_summary.csv",
        ("repository", "commit_count", "data_source"),
        ((summary.repository, summary.commit_count, summary.data_source),),
    )

    survey_summary = "\n".join(
        [
            f"Research question: {RESEARCH_QUESTION}",
            f"Question count: {len(questions)}",
            f"Question type counts: {question_type_counts()}",
            f"Leading question reviews: {len(leading_reviews)}",
            f"MSR repository: {summary.repository}",
            f"MSR data source: {summary.data_source}",
            f"MSR commit count: {summary.commit_count}",
        ]
    )
    (OUTPUTS / "lab8_summary.txt").write_text(survey_summary + "\n", encoding="utf-8")
    run_command_to_text(
        [sys.executable, "lab-8/survey_design.py"],
        OUTPUTS / "lab8_survey_demo.txt",
    )
    run_command_to_text(
        [sys.executable, "lab-8/msr_analysis.py"],
        OUTPUTS / "lab8_msr_demo.txt",
    )
    run_command_to_text(
        [sys.executable, "lab-8/telemetry_instrumentation.py"],
        OUTPUTS / "lab8_telemetry_demo.txt",
    )

    print("generated Lab 8 assets")


if __name__ == "__main__":
    main()
