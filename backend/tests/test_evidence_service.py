
from app.models.schemas import Requirement
from app.services.evidence_service import EvidenceService


service = EvidenceService()


def create_confirmed(evidence):

    return Requirement(
        category="Feature",
        title="Contact Form",
        description="Include a contact form.",
        status="Confirmed",
        evidence=evidence,
        reason="Explicitly requested.",
        priority="High"
    )


def test_valid_evidence():

    requirement = create_confirmed(
        "contact form"
    )

    results, warnings = service.verify_requirements(
        "Build a website with a contact form.",
        [requirement]
    )

    assert len(results) == 1
    assert len(warnings) == 0


def test_invalid_evidence():

    requirement = create_confirmed(
        "payment gateway"
    )

    results, warnings = service.verify_requirements(
        "Build a website.",
        [requirement]
    )

    assert len(results) == 0
    assert len(warnings) > 0


def test_duplicate_requirement():

    requirement = create_confirmed(
        "contact form"
    )

    results, warnings = service.verify_requirements(
        "Build a website with a contact form.",
        [requirement, requirement]
    )

    assert len(results) == 1
    assert len(warnings) == 1


def test_vague_design_detection():

    results, warnings = service.verify_requirements(
        "Build a modern website.",
        []
    )

    assert any(
        item.status == "Unclear"
        and item.evidence == "modern"
        for item in results
    )


def test_vague_deadline_detection():

    results, warnings = service.verify_requirements(
        "Complete the website ASAP.",
        []
    )

    assert any(
        item.status == "Unclear"
        and item.evidence == "ASAP"
        and item.priority == "High"
        for item in results
    )


def test_no_duplicate_vague_term():

    requirement = Requirement(
        category="Timeline",
        title="Deadline",
        description="Deadline needs clarification.",
        status="Unclear",
        evidence="ASAP",
        reason="No exact date provided.",
        priority="High",
        clarification_question="What is the deadline?"
    )

    results, warnings = service.verify_requirements(
        "Complete the project ASAP.",
        [requirement]
    )

    assert len(results) == 1


def test_case_sensitive_source_evidence():

    requirement = create_confirmed(
        "Contact Form"
    )

    results, warnings = service.verify_requirements(
        "Include a contact form.",
        [requirement]
    )

    assert len(results) == 0
    assert len(warnings) > 0

def test_unrelated_timeline_evidence():

    requirement = Requirement(
        category="Timeline",
        title="Deadline",
        description="Deadline needs clarification.",
        status="Unclear",
        evidence="Budget is INR 30000",
        reason="Deadline not specified.",
        priority="High",
        clarification_question="What is the deadline?"
    )

    results, warnings = service.verify_requirements(
        "Budget is INR 30000",
        [requirement]
    )

    assert len(results) == 0
    assert len(warnings) > 0


def test_unsupported_navigation():

    requirement = Requirement(
        category="Feature",
        title="Navigation",
        description="Include navigation links.",
        status="Confirmed",
        evidence="Home, About and Contact pages",
        reason="Explicitly requested.",
        priority="High"
    )

    results, warnings = service.verify_requirements(
        "Build Home, About and Contact pages",
        [requirement]
    )

    assert len(results) == 0
    assert len(warnings) > 0


def test_negative_requirement_as_constraint():

    requirement = Requirement(
        category="Feature",
        title="User Login",
        description="Do not include user login.",
        status="Confirmed",
        evidence="Do not include user login",
        reason="Explicitly excluded.",
        priority="High"
    )

    results, warnings = service.verify_requirements(
        "Build a website. Do not include user login.",
        [requirement]
    )

    assert len(results) == 1
    assert results[0].category == "Constraint"
