
from fastapi.testclient import TestClient

from app.main import app

from app.models.schemas import (
    Requirement,
    ExtractionResult
)

from app.services.ai_service import (
    AIService,
    AIServiceError
)


client = TestClient(app)


def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "BriefReady AI"


def test_health_endpoint():

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_endpoint(monkeypatch):

    def fake_extract(self, request_text):

        return ExtractionResult(
            requirements=[
                Requirement(
                    category="Feature",
                    title="Contact Form",
                    description="Include a contact form.",
                    status="Confirmed",
                    evidence="with a contact form",
                    reason="Explicitly requested.",
                    priority="High"
                )
            ]
        )

    monkeypatch.setattr(
        AIService,
        "extract_requirements",
        fake_extract
    )

    response = client.post(
        "/api/analyze",
        json={
            "request_text": (
                "Build a website with a contact form."
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["summary"]["confirmed"] == 1
    assert "Contact Form" in data["deliverables_checklist"]
    assert "project_brief" in data
    assert "client_questions" in data


def test_empty_request():

    response = client.post(
        "/api/analyze",
        json={"request_text": "   "}
    )

    assert response.status_code == 422


def test_missing_request_field():

    response = client.post(
        "/api/analyze",
        json={}
    )

    assert response.status_code == 422


def test_ai_service_failure(monkeypatch):

    def fake_failure(self, request_text):

        raise AIServiceError(
            "Model unavailable"
        )

    monkeypatch.setattr(
        AIService,
        "extract_requirements",
        fake_failure
    )

    response = client.post(
        "/api/analyze",
        json={"request_text": "Build a website."}
    )

    assert response.status_code == 503
