"""Survey design artefacts for Lab 8."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SurveyQuestion:
    """One questionnaire item."""

    identifier: str
    text: str
    question_type: str
    purpose: str
    scale: str


@dataclass(frozen=True)
class LeadingQuestionReview:
    """A biased survey question and a neutral rewrite."""

    identifier: str
    biased_question: str
    problem: str
    neutral_question: str


RESEARCH_QUESTION = (
    "How does remote work influence perceived code review quality and team "
    "communication in software engineering teams?"
)

LIKERT_SCALE = "1 - strongly disagree; 2 - disagree; 3 - neutral; 4 - agree; 5 - strongly agree"


def survey_questions() -> list[SurveyQuestion]:
    """Return a 12-question survey with demographic, Likert, and open items."""
    return [
        SurveyQuestion(
            "Q01",
            "How many years of professional software development experience do you have?",
            "demographic",
            "Segment responses by seniority.",
            "single choice: <1, 1-3, 4-6, 7-10, >10 years",
        ),
        SurveyQuestion(
            "Q02",
            "What is your primary role in the team?",
            "demographic",
            "Segment responses by role.",
            "single choice: developer, QA, team lead, product, other",
        ),
        SurveyQuestion(
            "Q03",
            "Which work format describes your current team?",
            "demographic",
            "Compare remote, hybrid, and office teams.",
            "single choice: remote, hybrid, office-first",
        ),
        SurveyQuestion(
            "Q04",
            "Code review feedback is delivered within an acceptable time in my team.",
            "likert",
            "Measure perceived review timeliness.",
            LIKERT_SCALE,
        ),
        SurveyQuestion(
            "Q05",
            "Remote work makes it easier to focus on reviewing code carefully.",
            "likert",
            "Measure perceived focus during review.",
            LIKERT_SCALE,
        ),
        SurveyQuestion(
            "Q06",
            "Important architectural concerns are discussed clearly during remote reviews.",
            "likert",
            "Measure communication quality for complex review topics.",
            LIKERT_SCALE,
        ),
        SurveyQuestion(
            "Q07",
            "I receive enough context to understand the purpose of pull requests.",
            "likert",
            "Measure contextual completeness.",
            LIKERT_SCALE,
        ),
        SurveyQuestion(
            "Q08",
            "Remote communication delays cause unresolved questions in code review.",
            "likert",
            "Measure a negative communication effect.",
            LIKERT_SCALE,
        ),
        SurveyQuestion(
            "Q09",
            "Review quality is more consistent when review rules are documented.",
            "likert",
            "Measure the influence of explicit process rules.",
            LIKERT_SCALE,
        ),
        SurveyQuestion(
            "Q10",
            "Remote code review helps distribute expertise across the team.",
            "likert",
            "Measure knowledge-sharing perception.",
            LIKERT_SCALE,
        ),
        SurveyQuestion(
            "Q11",
            "What is the most useful practice that improves code review in remote work?",
            "open",
            "Collect qualitative improvement ideas.",
            "free text",
        ),
        SurveyQuestion(
            "Q12",
            "What is the main communication problem you observe during remote reviews?",
            "open",
            "Collect qualitative problem descriptions.",
            "free text",
        ),
    ]


def leading_question_reviews() -> list[LeadingQuestionReview]:
    """Return biased survey items and neutral rewrites."""
    return [
        LeadingQuestionReview(
            "LQ-01",
            "Do you agree that remote work obviously improves code review quality?",
            "The wording suggests the expected answer and uses an evaluative adverb.",
            "How do you evaluate code review quality in your current work format?",
        ),
        LeadingQuestionReview(
            "LQ-02",
            "Does your team waste time because remote communication is inefficient?",
            "The wording assumes a negative cause before the respondent answers.",
            "How often do communication delays affect code review completion time?",
        ),
        LeadingQuestionReview(
            "LQ-03",
            "Is office work better for discussing complex pull requests?",
            "The question compares formats with an implied preferred answer.",
            "Which work format best supports discussion of complex pull requests, and why?",
        ),
    ]


def question_type_counts() -> dict[str, int]:
    """Return counts by survey question type."""
    counts: dict[str, int] = {}
    for question in survey_questions():
        counts[question.question_type] = counts.get(question.question_type, 0) + 1
    return counts


def main() -> None:
    print(RESEARCH_QUESTION)
    print(f"Question count: {len(survey_questions())}")
    print(f"Question type counts: {question_type_counts()}")
    print(f"Leading question reviews: {len(leading_question_reviews())}")


if __name__ == "__main__":
    main()
