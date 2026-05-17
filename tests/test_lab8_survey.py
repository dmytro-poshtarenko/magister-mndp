from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "lab8_survey_design",
    ROOT / "lab-8" / "survey_design.py",
)
assert SPEC is not None and SPEC.loader is not None
survey = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = survey
SPEC.loader.exec_module(survey)


def test_survey_has_required_question_mix() -> None:
    questions = survey.survey_questions()
    counts = survey.question_type_counts()

    assert 10 <= len(questions) <= 12
    assert counts["demographic"] >= 3
    assert counts["likert"] >= 5
    assert counts["open"] >= 1
    assert all(question.purpose for question in questions)


def test_likert_questions_use_five_point_scale() -> None:
    likert_questions = [
        question for question in survey.survey_questions() if question.question_type == "likert"
    ]

    assert likert_questions
    assert all("1 - strongly disagree" in question.scale for question in likert_questions)
    assert all("5 - strongly agree" in question.scale for question in likert_questions)


def test_leading_questions_have_neutral_rewrites() -> None:
    reviews = survey.leading_question_reviews()

    assert len(reviews) >= 3
    assert all(review.biased_question != review.neutral_question for review in reviews)
    assert all(review.problem for review in reviews)
