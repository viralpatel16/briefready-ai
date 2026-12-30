
import re

from app.models.schemas import (
    Requirement,
    ClarificationQuestion
)


class QuestionService:

    PRIORITY_ORDER = {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }

    CATEGORY_ORDER = {
        "Deliverable": 0,
        "Feature": 1,
        "Timeline": 2,
        "Responsibility": 3,
        "Constraint": 4,
        "Acceptance Criteria": 5,
        "Content": 6,
        "Budget": 7,
        "Technology": 8,
        "Design": 9,
        "Other": 10
    }

    def generate_questions(
        self,
        requirements: list[Requirement],
        limit: int = 5
    ) -> list[ClarificationQuestion]:

        candidates = [
            requirement
            for requirement in requirements
            if requirement.status in ("Missing", "Unclear")
            and requirement.clarification_question
        ]

        candidates.sort(
            key=lambda requirement: (
                self.PRIORITY_ORDER[requirement.priority],
                self.CATEGORY_ORDER[requirement.category]
            )
        )

        questions = []
        seen = set()

        for requirement in candidates:

            question = (
                requirement.clarification_question.strip()
            )

            normalized = re.sub(
                r"\W+",
                " ",
                question.casefold()
            ).strip()

            if not normalized or normalized in seen:
                continue

            seen.add(normalized)

            questions.append(
                ClarificationQuestion(
                    question=question,
                    priority=requirement.priority,
                    category=requirement.category
                )
            )

        return questions[:max(0, limit)]
