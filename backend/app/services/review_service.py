import re

from app.models.schemas import Requirement


class ReviewService:

    GENERIC_WORDS = {
        "a", "an", "the", "of", "for", "and",
        "project", "product", "deliverable",
        "requirement", "requirements",
        "scope", "type", "output"
    }

    AMBIGUITY_PATTERN = (
        r"\b(modern|simple|fast|affordable|"
        r"secure|scalable|optional|maybe|"
        r"possibly|might|could|if|unless|"
        r"not|no|never|without|except|"
        r"excluding|or|but)\b"
    )

    LIST_PATTERN = (
        r"\b(?:it\s+)?(?:should|must)\s+"
        r"(?:show|display|contain|include|"
        r"track|report|provide|support)\s+"
        r"([^\n.!?;:]{1,180})"
    )

    EXCLUSION_PATTERN = (
        r"^(?:do not|must not|should not|never)\s+"
        r"(?:include|add|implement|enable|support|use)\s+"
        r"(.+)$"
    )

    def has_scope_support(
        self,
        requirement: Requirement
    ) -> bool:

        title_words = set(
            re.findall(
                r"\w+",
                requirement.title.casefold()
            )
        ) - self.GENERIC_WORDS

        evidence_words = set(
            re.findall(
                r"\w+",
                (requirement.evidence or "").casefold()
            )
        )

        return title_words.issubset(evidence_words)

    def explicit_list_items(
        self,
        original_request: str
    ) -> set[str]:

        items_found = set()

        # Avoid automatically confirming items when
        # conditional or negative wording is present.

        if re.search(
            self.AMBIGUITY_PATTERN,
            original_request,
            re.IGNORECASE
        ):
            return items_found

        for match in re.finditer(
            self.LIST_PATTERN,
            original_request,
            re.IGNORECASE
        ):

            preceding = (
                original_request[:match.start()].rstrip()
            )

            if preceding and preceding[-1] not in ".!?;":
                continue

            items = [
                item.strip()
                for item in re.split(
                    r",\s*(?:and\s+)?|\s+and\s+",
                    match.group(1)
                )
                if item.strip()
            ]

            if not 2 <= len(items) <= 10:
                continue

            if not all(
                re.fullmatch(r"[\w][\w -]*", item)
                for item in items
            ):
                continue

            items_found.update(items)

        return items_found

    def expand_exclusion(
        self,
        original_request: str,
        evidence: str
    ) -> str:

        if not re.fullmatch(
            self.EXCLUSION_PATTERN,
            evidence,
            re.IGNORECASE
        ):
            return evidence

        candidates = []

        for match in re.finditer(
            re.escape(evidence)
            + r"([^\n.!?;:]{0,180})",
            original_request
        ):

            suffix = match.group(1)

            # Only expand a simple coordinated list.

            if not re.match(
                r"(?:\s+or\s+|\s+and\s+|,\s*)",
                suffix,
                re.IGNORECASE
            ):
                continue

            full_evidence = match.group().strip()

            exclusion = re.fullmatch(
                self.EXCLUSION_PATTERN,
                full_evidence,
                re.IGNORECASE
            )

            if not exclusion:
                continue

            excluded_items = [
                item.strip()
                for item in re.split(
                    r",\s*(?:and\s+|or\s+)?"
                    r"|\s+(?:and|or)\s+",
                    exclusion.group(1)
                )
                if item.strip()
            ]

            if not 2 <= len(excluded_items) <= 10:
                continue

            if not all(
                re.fullmatch(r"[\w][\w -]*", item)
                for item in excluded_items
            ):
                continue

            if any(
                re.search(
                    self.AMBIGUITY_PATTERN,
                    item,
                    re.IGNORECASE
                )
                for item in excluded_items
            ):
                continue

            # Do not expand when an excluded item
            # is also mentioned outside this clause.

            outside_clause = (
                original_request[:match.start()]
                + original_request[match.end():]
            )

            if any(
                re.search(
                    r"(?<!\w)"
                    + re.escape(item)
                    + r"(?!\w)",
                    outside_clause,
                    re.IGNORECASE
                )
                for item in excluded_items
            ):
                continue

            candidates.append(full_evidence)

        candidates = list(dict.fromkeys(candidates))

        if len(candidates) == 1:
            return candidates[0]

        return evidence

    def review(
        self,
        original_request: str,
        requirements: list[Requirement]
    ) -> tuple[list[Requirement], list[str]]:

        reviewed = []
        warnings = []
        seen = set()

        list_items = self.explicit_list_items(
            original_request
        )

        for requirement in requirements:

            evidence = requirement.evidence or ""

            # Prevent unsupported project-type assumptions
            # from appearing as clarification questions.

            if (
                requirement.category == "Deliverable"
                and requirement.status == "Unclear"
                and not self.has_scope_support(requirement)
            ):

                warnings.append(
                    f"Rejected unsupported project type: "
                    f"{requirement.title}"
                )

                continue

            # Explicit affirmative list items are confirmed.
            # This does not approve their unspecified details.

            if (
                requirement.status == "Unclear"
                and requirement.category in (
                    "Feature",
                    "Content"
                )
                and evidence in list_items
            ):

                requirement = requirement.model_copy(
                    update={
                        "status": "Confirmed",
                        "description": (
                            f"Include {evidence}."
                        ),
                        "reason": (
                            "Explicitly included in a simple "
                            "affirmative source list."
                        ),
                        "clarification_question": None
                    }
                )

                warnings.append(
                    f"Confirmed explicitly listed item: "
                    f"{requirement.title}"
                )

            # Preserve complete explicit exclusion lists.

            if (
                requirement.category == "Constraint"
                and requirement.status == "Confirmed"
                and evidence
            ):

                expanded = self.expand_exclusion(
                    original_request,
                    evidence
                )

                if expanded != evidence:

                    requirement = requirement.model_copy(
                        update={
                            "title": "Explicit Exclusions",
                            "description": expanded,
                            "evidence": expanded,
                            "reason": (
                                "Complete original exclusion "
                                "list preserved."
                            )
                        }
                    )

                    warnings.append(
                        "Expanded explicit exclusion evidence."
                    )

            key = (
                requirement.category,
                requirement.status,
                requirement.title.casefold(),
                requirement.evidence
            )

            if key in seen:
                continue

            seen.add(key)
            reviewed.append(requirement)

        return reviewed, warnings