from app.models.schemas import Requirement
from app.services.evidence_service import EvidenceService


def create_requirement(title, evidence):

    return Requirement(
        category="Feature",
        title=title,
        description=f"Include {title}.",
        status="Confirmed",
        evidence=evidence,
        reason="Explicitly requested.",
        priority="High",
        clarification_question=None
    )


def test_profit_evidence_recovery():

    source = (
        "Create a Power BI dashboard. "
        "It should show monthly revenue, "
        "profit and regional performance."
    )

    requirement = create_requirement(
        "Profit",
        "It should show profit"
    )

    verified, warnings = EvidenceService().verify_requirements(
        source,
        [requirement]
    )

    assert len(verified) == 1
    assert verified[0].status == "Confirmed"
    assert verified[0].evidence in source
    assert "profit" in verified[0].evidence
    assert any(
        "Repaired" in warning
        for warning in warnings
    )


def test_regional_performance_recovery():

    source = (
        "It should show monthly revenue, "
        "profit and regional performance."
    )

    requirement = create_requirement(
        "Regional Performance",
        "It should show regional performance"
    )

    verified, warnings = EvidenceService().verify_requirements(
        source,
        [requirement]
    )

    assert len(verified) == 1
    assert verified[0].evidence in source
    assert "regional performance" in verified[0].evidence


def test_invented_feature_rejected():

    source = (
        "It should show monthly revenue "
        "and profit."
    )

    requirement = create_requirement(
        "AI Forecasting",
        "It should show AI forecasting"
    )

    verified, warnings = EvidenceService().verify_requirements(
        source,
        [requirement]
    )

    assert len(verified) == 0

    assert any(
        "Rejected unsupported finding" in warning
        for warning in warnings
    )


def test_negated_list_not_recovered():

    source = (
        "It should show monthly revenue "
        "and not profit."
    )

    requirement = create_requirement(
        "Profit",
        "It should show profit"
    )

    verified, warnings = EvidenceService().verify_requirements(
        source,
        [requirement]
    )

    assert len(verified) == 0


def test_conditional_list_not_recovered():

    source = (
        "It should show monthly revenue "
        "and profit if data is available."
    )

    requirement = create_requirement(
        "Profit",
        "It should show profit"
    )

    verified, warnings = EvidenceService().verify_requirements(
        source,
        [requirement]
    )

    assert len(verified) == 0


def test_valid_evidence_preserved():

    source = "It should show monthly revenue."

    requirement = create_requirement(
        "Monthly Revenue",
        "It should show monthly revenue"
    )

    verified, warnings = EvidenceService().verify_requirements(
        source,
        [requirement]
    )

    assert len(verified) == 1
    assert verified[0].evidence == requirement.evidence
    assert not warnings