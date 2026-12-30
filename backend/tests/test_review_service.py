from app.models.schemas import Requirement
from app.services.review_service import ReviewService


def requirement(
    title,
    category,
    evidence,
    status="Unclear"
):

    return Requirement(
        category=category,
        title=title,
        description=title,
        status=status,
        evidence=evidence,
        reason="Test finding.",
        priority="High",
        clarification_question=(
            None if status == "Confirmed"
            else "Please clarify this requirement."
        )
    )


def test_explicit_metric_confirmed():

    source = (
        "Create a dashboard. It should show "
        "monthly revenue, profit and regional performance."
    )

    item = requirement(
        "Profit visualization",
        "Feature",
        "profit"
    )

    reviewed, warnings = ReviewService().review(
        source,
        [item]
    )

    assert reviewed[0].status == "Confirmed"
    assert reviewed[0].evidence == "profit"
    assert reviewed[0].clarification_question is None


def test_explicit_content_confirmed():

    source = (
        "Create a brochure. It should contain "
        "event details, registration information "
        "and sponsor logos."
    )

    item = requirement(
        "Registration information",
        "Content",
        "registration information"
    )

    reviewed, warnings = ReviewService().review(
        source,
        [item]
    )

    assert reviewed[0].status == "Confirmed"


def test_unsupported_project_type_rejected():

    source = "I need something modern for my business."

    item = requirement(
        "Business website",
        "Deliverable",
        "I need something modern for my business"
    )

    reviewed, warnings = ReviewService().review(
        source,
        [item]
    )

    assert not reviewed

    assert any(
        "unsupported project type" in warning
        for warning in warnings
    )


def test_complete_exclusion_preserved():

    source = (
        "Build a portfolio website. "
        "Do not include payment integration or user login."
    )

    item = requirement(
        "No payment integration",
        "Constraint",
        "Do not include payment integration",
        "Confirmed"
    )

    reviewed, warnings = ReviewService().review(
        source,
        [item]
    )

    assert reviewed[0].evidence == (
        "Do not include payment integration or user login"
    )


def test_conditional_list_not_confirmed():

    source = (
        "It should show revenue and profit "
        "if data is available."
    )

    item = requirement(
        "Profit",
        "Feature",
        "profit"
    )

    reviewed, warnings = ReviewService().review(
        source,
        [item]
    )

    assert reviewed[0].status == "Unclear"


def test_conflicting_feature_not_confirmed():

    source = (
        "It should include search and login. "
        "Do not include login."
    )

    item = requirement(
        "Login",
        "Feature",
        "login"
    )

    reviewed, warnings = ReviewService().review(
        source,
        [item]
    )

    assert reviewed[0].status == "Unclear"