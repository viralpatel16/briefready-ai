
import json

import pytest

from app.services.ai_service import (
    AIService,
    AIServiceError
)


def test_recover_partial_response():

    content = json.dumps({
        "requirements": [
            {
                "category": "Feature",
                "title": "Revenue",
                "description": "Show revenue.",
                "status": "Confirmed",
                "evidence": "revenue",
                "reason": "Explicitly requested.",
                "priority": "High",
                "clarification_question": None
            },
            {
                "category": "Timeline",
                "title": "Deadline",
                "description": "Deadline unknown.",
                "status": "Unclear",
                "evidence": None,
                "reason": "No date specified.",
                "priority": "High",
                "clarification_question": (
                    "What is the deadline?"
                )
            }
        ]
    })

    result, warnings = (
        AIService.recover_valid_requirements(content)
    )

    assert len(result.requirements) == 1

    assert result.requirements[0].title == "Revenue"

    assert len(warnings) == 1


def test_malformed_json_rejected():

    with pytest.raises(AIServiceError):

        AIService.recover_valid_requirements(
            "This is not JSON"
        )


def test_all_invalid_findings_rejected():

    content = json.dumps({
        "requirements": [
            {
                "title": "Invalid requirement"
            }
        ]
    })

    with pytest.raises(AIServiceError):

        AIService.recover_valid_requirements(content)
