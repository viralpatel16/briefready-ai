from app.models.schemas import Requirement
from app.services.gap_service import GapService
from app.services.question_service import QuestionService


def test_missing_project_scope_detected():

    result = GapService().detect_missing_requirements(
        "I need something modern for my business.",
        []
    )

    scope = next(
        item for item in result
        if item.title == "Project Deliverable"
    )

    assert scope.status == "Missing"
    assert scope.evidence is None
    assert scope.priority == "High"


def test_confirmed_project_scope_not_duplicated():

    requirement = Requirement(
        category="Deliverable",
        title="Website",
        description="Build a website.",
        status="Confirmed",
        evidence="Build a website",
        reason="Explicitly requested.",
        priority="High",
        clarification_question=None
    )

    result = GapService().detect_missing_requirements(
        "Build a website.",
        [requirement]
    )

    assert not any(
        item.title == "Project Deliverable"
        for item in result
    )


def test_scope_question_has_high_priority():

    requirements = GapService().detect_missing_requirements(
        "I need something modern for my business.",
        []
    )

    questions = QuestionService().generate_questions(
        requirements
    )

    assert questions[0].question == (
        "What type of product or deliverable do you need?"
    )


def test_existing_scope_question_not_duplicated():

    requirement = Requirement(
        category="Deliverable",
        title="Project Type",
        description="Project type needs confirmation.",
        status="Missing",
        evidence=None,
        reason="Project type is unspecified.",
        priority="High",
        clarification_question=(
            "What type of product do you need?"
        )
    )

    result = GapService().detect_missing_requirements(
        "I need something for my business.",
        [requirement]
    )

    scope_items = [
        item for item in result
        if item.category == "Deliverable"
    ]

    assert len(scope_items) == 1