
from app.models.schemas import Requirement
from app.services.gap_service import GapService
from app.services.question_service import QuestionService


gap_service = GapService()
question_service = QuestionService()


def missing_requirement(
    category,
    question,
    priority="High"
):
    return Requirement(
        category=category,
        title=category,
        description="To be confirmed.",
        status="Missing",
        evidence=None,
        reason="Not specified.",
        priority=priority,
        clarification_question=question
    )


def test_missing_budget():

    result = gap_service.detect_missing_requirements(
        "Build a website.",
        []
    )

    assert any(
        item.category == "Budget"
        for item in result
    )


def test_budget_already_mentioned():

    result = gap_service.detect_missing_requirements(
        "Build a website with a budget of 5000.",
        []
    )

    assert not any(
        item.category == "Budget"
        for item in result
    )


def test_existing_budget_not_duplicated():

    existing = missing_requirement(
        "Budget",
        "What is your budget?"
    )

    result = gap_service.detect_missing_requirements(
        "Build a website.",
        [existing]
    )

    assert sum(
        item.category == "Budget"
        for item in result
    ) == 1


def test_website_specific_pages():

    result = gap_service.detect_missing_requirements(
        "Build a website.",
        []
    )

    assert any(
        item.title == "Required Website Pages"
        for item in result
    )


def test_non_website_request():

    result = gap_service.detect_missing_requirements(
        "Create a Power BI sales dashboard.",
        []
    )

    assert not any(
        item.title == "Required Website Pages"
        for item in result
    )


def test_high_priority_question_first():

    budget = missing_requirement(
        "Budget",
        "What is the budget?",
        "Medium"
    )

    timeline = missing_requirement(
        "Timeline",
        "What is the deadline?",
        "High"
    )

    questions = question_service.generate_questions(
        [budget, timeline]
    )

    assert questions[0].priority == "High"


def test_duplicate_questions_removed():

    requirement = missing_requirement(
        "Budget",
        "What is your budget?"
    )

    questions = question_service.generate_questions(
        [requirement, requirement]
    )

    assert len(questions) == 1


def test_question_limit():

    requirements = [
        missing_requirement(
            "Other",
            f"Clarification question {number}?"
        )
        for number in range(10)
    ]

    questions = question_service.generate_questions(
        requirements,
        limit=5
    )

    assert len(questions) == 5
