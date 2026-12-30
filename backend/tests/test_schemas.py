
import pytest

from pydantic import ValidationError
from app.models.schemas import AnalyzeRequest, Requirement


def test_valid_request():
    request = AnalyzeRequest(
        request_text="Build a website with a contact form."
    )
    assert request.request_text == (
        "Build a website with a contact form."
    )


def test_empty_request():
    with pytest.raises(ValidationError):
        AnalyzeRequest(request_text="   ")


def test_confirmed_requirement():
    requirement = Requirement(
        category="Feature",
        title="Contact Form",
        description="Website must include a contact form.",
        status="Confirmed",
        evidence="with a contact form",
        reason="Explicitly mentioned by the client.",
        priority="High"
    )

    assert requirement.status == "Confirmed"


def test_confirmed_without_evidence():
    with pytest.raises(ValidationError):
        Requirement(
            category="Feature",
            title="Payment Gateway",
            description="Payment gateway integration.",
            status="Confirmed",
            reason="No supporting evidence.",
            priority="High"
        )


def test_missing_requirement():
    requirement = Requirement(
        category="Budget",
        title="Project Budget",
        description="Budget has not been specified.",
        status="Missing",
        evidence=None,
        reason="The request does not mention budget.",
        priority="High",
        clarification_question="What is your project budget?"
    )

    assert requirement.status == "Missing"


def test_missing_without_question():
    with pytest.raises(ValidationError):
        Requirement(
            category="Timeline",
            title="Deadline",
            description="Deadline not specified.",
            status="Missing",
            reason="No deadline mentioned.",
            priority="High"
        )
