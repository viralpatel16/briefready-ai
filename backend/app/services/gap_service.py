import re

from app.models.schemas import Requirement


class GapService:

    GENERAL_CHECKLIST = [
        {
            "category": "Budget",
            "title": "Project Budget",
            "priority": "Medium",
            "pattern": r"\bbudget\b|\bcost\b|\bprice\b|₹|\$",
            "question": "What is the project budget?"
        },
        {
            "category": "Timeline",
            "title": "Delivery Deadline",
            "priority": "High",
            "pattern": (
                r"\bdeadline\b|\bdate\b|"
                r"\bweeks?\b|\bdays?\b|\basap\b"
            ),
            "question": "What is the expected delivery deadline?"
        },
        {
            "category": "Responsibility",
            "title": "Project Responsibilities",
            "priority": "High",
            "pattern": (
                r"\bresponsib|\bprovide\b|"
                r"\bsupply\b|\bapproval\b"
            ),
            "question": (
                "Who will provide the required materials "
                "and approve the final deliverables?"
            )
        },
        {
            "category": "Acceptance Criteria",
            "title": "Acceptance Criteria",
            "priority": "High",
            "pattern": (
                r"\bacceptance\b|"
                r"\bdefinition of done\b|"
                r"\bsuccess criteria\b"
            ),
            "question": (
                "What conditions must be met for the "
                "project to be considered complete?"
            )
        }
    ]

    WEBSITE_CHECKLIST = [
        {
            "category": "Deliverable",
            "title": "Required Website Pages",
            "priority": "High",
            "pattern": r"\bpages?\b|\bsections?\b|\bhomepage\b",
            "question": "Which pages or sections are required?"
        },
        {
            "category": "Content",
            "title": "Website Content",
            "priority": "High",
            "pattern": r"\bcontent\b|\bimages?\b|\bcopywriting\b",
            "question": (
                "What website content is required and "
                "who will provide it?"
            )
        }
    ]

    def detect_missing_project_scope(
        self,
        requirements: list[Requirement]
    ) -> list[Requirement]:

        results = list(requirements)

        # A verified deliverable or an existing
        # unresolved deliverable may already cover scope.

        scope_detected = any(
            requirement.category == "Deliverable"
            and requirement.status in (
                "Confirmed",
                "Unclear"
            )
            for requirement in results
        )

        if scope_detected:
            return results

        # Prevent duplicate project-scope questions.

        scope_pattern = (
            r"\bproject scope\b|"
            r"\bproject type\b|"
            r"\bproject deliverable\b|"
            r"\bprimary deliverable\b|"
            r"\bintended output\b|"
            r"\btype of product\b|"
            r"\btype of deliverable\b"
        )

        existing_scope_question = any(
            requirement.category == "Deliverable"
            and requirement.status == "Missing"
            and re.search(
                scope_pattern,
                requirement.title
                + " "
                + (requirement.clarification_question or ""),
                re.IGNORECASE
            )
            for requirement in results
        )

        if existing_scope_question:
            return results

        # Do not invent a project type when no
        # primary deliverable was reliably extracted.

        results.append(
            Requirement(
                category="Deliverable",
                title="Project Deliverable",
                description=(
                    "The intended project output requires "
                    "confirmation."
                ),
                status="Missing",
                evidence=None,
                reason=(
                    "No primary deliverable was reliably "
                    "identified during requirement analysis. "
                    "The intended output should be confirmed."
                ),
                priority="High",
                clarification_question=(
                    "What type of product or deliverable "
                    "do you need?"
                )
            )
        )

        return results

    def detect_missing_requirements(
        self,
        original_request: str,
        requirements: list[Requirement]
    ) -> list[Requirement]:

        # Identify missing project scope before
        # applying the general decision checklist.

        results = self.detect_missing_project_scope(
            requirements
        )

        checklist = list(self.GENERAL_CHECKLIST)

        if re.search(
            r"\bwebsite\b|\bweb site\b|"
            r"\bwebpage\b|\blanding page\b",
            original_request,
            re.IGNORECASE
        ):
            checklist.extend(self.WEBSITE_CHECKLIST)

        for item in checklist:

            category = item["category"]
            pattern = item["pattern"]

            # Avoid marking a topic missing when
            # potentially relevant wording is present.

            if re.search(
                pattern,
                original_request,
                re.IGNORECASE
            ):
                continue

            already_covered = any(
                requirement.category == category
                and (
                    category != "Deliverable"
                    or re.search(
                        pattern,
                        requirement.title
                        + " "
                        + (requirement.evidence or ""),
                        re.IGNORECASE
                    )
                )
                for requirement in results
            )

            if already_covered:
                continue

            results.append(
                Requirement(
                    category=category,
                    title=item["title"],
                    description=(
                        item["title"]
                        + ": To be confirmed."
                    ),
                    status="Missing",
                    evidence=None,
                    reason=(
                        "No corresponding decision was detected "
                        "by the applicable project checklist."
                    ),
                    priority=item["priority"],
                    clarification_question=item["question"]
                )
            )

        return results