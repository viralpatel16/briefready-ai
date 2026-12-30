import re

from app.models.schemas import Requirement


class EvidenceService:

    VAGUE_TERMS = {
        "modern": (
            "Design",
            "Modern Design",
            "What design style or reference websites do you prefer?"
        ),
        "simple": (
            "Design",
            "Simple Design",
            "What specific features or design elements are required?"
        ),
        "ASAP": (
            "Timeline",
            "Unclear Deadline",
            "What is the exact delivery deadline?"
        ),
        "quickly": (
            "Timeline",
            "Unclear Delivery Time",
            "When should the project be completed?"
        ),
        "user-friendly": (
            "Design",
            "User-Friendly Design",
            "What usability requirements should the product meet?"
        ),
        "secure": (
            "Constraint",
            "Security Requirements",
            "What specific security requirements must be followed?"
        ),
        "fast": (
            "Constraint",
            "Performance Requirements",
            "What performance targets should the product meet?"
        ),
        "scalable": (
            "Constraint",
            "Scalability Requirements",
            "What expected user load or traffic should be supported?"
        )
    }

    NEGATION_PATTERN = (
        r"\b(do not|must not|should not|"
        r"mustn't|no|without|never)\b"
    )

    RECOVERY_BLOCKERS = (
        r"\b(not|no|never|without|except|unless|"
        r"optional|optionally|maybe|possibly|"
        r"might|could|if|or|instead|only|"
        r"excluding|later|but|depending)\b"
    )

    def has_timeline_evidence(self, evidence: str) -> bool:

        pattern = (
            r"\b(asap|deadline|date|today|tomorrow|"
            r"soon|quickly|immediately|"
            r"next|weekend|days?|weeks?|months?|hours?|"
            r"monday|tuesday|wednesday|thursday|"
            r"friday|saturday|sunday|"
            r"january|february|march|april|may|june|"
            r"july|august|september|october|"
            r"november|december|"
            r"jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)"
            r"\b|\b\d{1,4}[-/]\d{1,2}([-/]\d{1,4})?\b"
        )

        return bool(
            re.search(pattern, evidence, re.IGNORECASE)
        )

    def has_title_support(
        self,
        title: str,
        evidence: str
    ) -> bool:

        generic_words = {
            "the", "a", "an", "of", "for",
            "and", "include", "feature",
            "page", "functionality"
        }

        title_words = (
            set(re.findall(r"\w+", title.casefold()))
            - generic_words
        )

        evidence_words = set(
            re.findall(r"\w+", evidence.casefold())
        )

        return bool(title_words & evidence_words)

    def recover_list_evidence(
        self,
        original_request: str,
        requirement: Requirement
    ) -> str | None:
        """
        Recover an exact source quotation when the AI incorrectly
        expands a feature from an explicitly stated list.

        Recovery is intentionally restricted to simple,
        affirmative feature lists.
        """

        if requirement.status != "Confirmed":
            return None

        if requirement.category != "Feature":
            return None

        evidence = requirement.evidence or ""
        title = requirement.title.strip()

        if not evidence or not title:
            return None

        if re.search(
            self.RECOVERY_BLOCKERS,
            evidence,
            re.IGNORECASE
        ):
            return None

        # Example:
        # Evidence: "It should show profit"
        # Prefix: "It should show "
        # Target: "profit"

        match = re.search(
            r"(?<!\w)" + re.escape(title) + r"$",
            evidence,
            re.IGNORECASE
        )

        if not match:
            return None

        prefix = evidence[:match.start()]
        target = evidence[match.start():]

        allowed_prefix = (
            r"(?:It (?:should|must|will) )?"
            r"(?:show|display|include|track|report|"
            r"provide|support) "
        )

        if not re.fullmatch(
            allowed_prefix,
            prefix,
            re.IGNORECASE
        ):
            return None

        source_pattern = (
            re.escape(prefix)
            + r"([^\n.!?;:]{1,180})"
            + r"(?=[.!?;:\n]|$)"
        )

        candidates = []

        for source_match in re.finditer(
            source_pattern,
            original_request
        ):

            # Restrict recovery to a complete clause beginning
            # at the start of the request or after punctuation.

            preceding_text = original_request[
                :source_match.start()
            ].rstrip()

            if (
                preceding_text
                and preceding_text[-1] not in ".!?;"
            ):
                continue

            source_quote = source_match.group(0).rstrip()
            list_content = source_match.group(1).strip()

            if re.search(
                self.RECOVERY_BLOCKERS,
                source_quote,
                re.IGNORECASE
            ):
                continue

            # Split comma-separated and "and"-joined items,
            # including lists with an Oxford comma.

            items = [
                item.strip()
                for item in re.split(
                    r",\s*(?:and\s+)?|\s+and\s+",
                    list_content
                )
                if item.strip()
            ]

            if not 2 <= len(items) <= 6:
                continue

            # Reject complex clauses rather than treating
            # them as simple confirmed feature lists.

            if not all(
                re.fullmatch(
                    r"[\w][\w -]*",
                    item
                )
                for item in items
            ):
                continue

            # Match the explicit feature item exactly.
            # Do not use fuzzy matching or invented evidence.

            if target not in items:
                continue

            if source_quote not in original_request:
                continue

            if not self.has_title_support(
                title,
                source_quote
            ):
                continue

            candidates.append(source_quote)

        unique_candidates = list(dict.fromkeys(candidates))

        # Reject ambiguous recovery candidates.

        if len(unique_candidates) != 1:
            return None

        return unique_candidates[0]

    def verify_requirements(
        self,
        original_request: str,
        requirements: list[Requirement]
    ) -> tuple[list[Requirement], list[str]]:

        verified = []
        warnings = []
        seen = set()

        for requirement in requirements:

            if requirement.status in ("Confirmed", "Unclear"):

                evidence = requirement.evidence

                if (
                    not evidence
                    or evidence not in original_request
                ):

                    recovered_evidence = (
                        self.recover_list_evidence(
                            original_request,
                            requirement
                        )
                    )

                    if recovered_evidence:

                        requirement = requirement.model_copy(
                            update={
                                "evidence": recovered_evidence,
                                "reason": (
                                    "Explicitly stated in the "
                                    "original feature list. "
                                    "Source quotation recovered "
                                    "by deterministic verification."
                                )
                            }
                        )

                        warnings.append(
                            f"Repaired coordinated-list evidence: "
                            f"{requirement.title}"
                        )

                    else:

                        warnings.append(
                            f"Rejected unsupported finding: "
                            f"{requirement.title}"
                        )

                        continue

            evidence = requirement.evidence or ""

            # Validate the final source quotation.

            if (
                requirement.status in ("Confirmed", "Unclear")
                and (
                    not evidence
                    or evidence not in original_request
                )
            ):

                warnings.append(
                    f"Rejected invalid source evidence: "
                    f"{requirement.title}"
                )

                continue

            # Timeline requirements must contain relevant
            # date or deadline evidence.

            if (
                requirement.category == "Timeline"
                and requirement.status in (
                    "Confirmed", "Unclear"
                )
                and not self.has_timeline_evidence(evidence)
            ):

                warnings.append(
                    f"Rejected unrelated timeline evidence: "
                    f"{requirement.title}"
                )

                continue

            # Validate confirmed deliverables and features.

            if (
                requirement.status == "Confirmed"
                and requirement.category in (
                    "Feature", "Deliverable"
                )
            ):

                # Negative requirements are constraints.

                if re.search(
                    self.NEGATION_PATTERN,
                    evidence,
                    re.IGNORECASE
                ):

                    requirement = requirement.model_copy(
                        update={
                            "category": "Constraint",
                            "title": "Explicit Exclusion",
                            "description": evidence,
                            "reason": (
                                "The client explicitly excluded "
                                "this functionality."
                            )
                        }
                    )

                elif not self.has_title_support(
                    requirement.title,
                    evidence
                ):

                    warnings.append(
                        f"Rejected unsupported requirement claim: "
                        f"{requirement.title}"
                    )

                    continue

            # Remove duplicate requirements.

            duplicate_key = (
                requirement.category,
                requirement.status,
                requirement.title.strip().casefold(),
                requirement.evidence
            )

            if duplicate_key in seen:

                warnings.append(
                    f"Removed duplicate finding: "
                    f"{requirement.title}"
                )

                continue

            seen.add(duplicate_key)
            verified.append(requirement)

        # Detect common vague wording missed by the AI.

        verified = self.detect_vague_terms(
            original_request,
            verified
        )

        if not verified:

            warnings.append(
                "No reliable findings were produced. "
                "Manual review is required."
            )

        return verified, warnings

    def detect_vague_terms(
        self,
        original_request: str,
        requirements: list[Requirement]
    ) -> list[Requirement]:

        results = list(requirements)

        for term, details in self.VAGUE_TERMS.items():

            pattern = (
                r"(?<!\w)"
                + re.escape(term)
                + r"(?!\w)"
            )

            match = re.search(
                pattern,
                original_request,
                flags=re.IGNORECASE
            )

            if not match:
                continue

            category, title, question = details

            already_detected = any(

                requirement.status == "Unclear"

                and requirement.category == category

                and requirement.evidence

                and re.search(
                    pattern,
                    requirement.evidence,
                    flags=re.IGNORECASE
                )

                for requirement in results
            )

            if already_detected:
                continue

            results.append(
                Requirement(
                    category=category,
                    title=title,
                    description=(
                        f"The wording '{match.group()}' "
                        "requires further clarification."
                    ),
                    status="Unclear",
                    evidence=match.group(),
                    reason=(
                        "Potentially ambiguous wording detected "
                        "by deterministic review rules."
                    ),
                    priority=(
                        "High"
                        if category == "Timeline"
                        else "Medium"
                    ),
                    clarification_question=question
                )
            )

        return results