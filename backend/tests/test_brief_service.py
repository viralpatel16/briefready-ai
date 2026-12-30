
from app.models.schemas import Requirement
from app.services.brief_service import BriefService


service = BriefService()


def confirmed_requirement():

    return Requirement(
        category="Feature",
        title="Contact Form",
        description="Include a contact form.",
        status="Confirmed",
        evidence="with a contact form",
        reason="Explicitly mentioned.",
        priority="High"
    )


def missing_requirement():

    return Requirement(
        category="Budget",
        title="Budget",
        description="Budget is unknown.",
        status="Missing",
        evidence=None,
        reason="Not specified.",
        priority="Medium",
        clarification_question="What is your budget?"
    )


def test_summary_counts():

    requirements = [
        confirmed_requirement(),
        missing_requirement()
    ]

    summary = service.generate_summary(requirements)

    assert summary.total == 2
    assert summary.confirmed == 1
    assert summary.unclear == 0
    assert summary.missing == 1


def test_confirmed_deliverable():

    result = service.generate_deliverables(
        [confirmed_requirement()]
    )

    assert result == ["Contact Form"]


def test_missing_not_in_checklist():

    result = service.generate_deliverables(
        [missing_requirement()]
    )

    assert result == []


def test_duplicate_deliverables():

    requirement = confirmed_requirement()

    result = service.generate_deliverables(
        [requirement, requirement]
    )

    assert len(result) == 1


def test_unknown_field_placeholder():

    brief = service.generate_brief(
        [missing_requirement()],
        []
    )

    assert "Budget: To be confirmed." in brief


def test_original_evidence_preserved():

    brief = service.generate_brief(
        [confirmed_requirement()],
        []
    )

    assert "with a contact form" in brief


def test_empty_brief():

    brief = service.generate_brief([], [])

    assert "No confirmed requirements detected" in brief


def test_negated_deliverable_excluded():

    requirement = Requirement(
        category="Feature",
        title="Payment Gateway",
        description="Payment gateway is not required.",
        status="Confirmed",
        evidence="No payment gateway is required",
        reason="Explicitly excluded.",
        priority="High"
    )

    result = service.generate_deliverables(
        [requirement]
    )

    assert result == []
