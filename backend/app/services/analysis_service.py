
from app.models.schemas import AnalysisResponse

from app.services.ai_service import AIService
from app.services.evidence_service import EvidenceService
from app.services.gap_service import GapService
from app.services.question_service import QuestionService
from app.services.brief_service import BriefService


class AnalysisService:

    def __init__(self):

        self.ai_service = AIService()

        self.evidence_service = EvidenceService()

        self.gap_service = GapService()

        self.question_service = QuestionService()

        self.brief_service = BriefService()

    def analyze(
        self,
        request_text: str
    ) -> AnalysisResponse:

        # Step 1: Extract candidate requirements using AI.
        extracted = self.ai_service.extract_requirements(
            request_text
        )

        # Step 2: Verify original evidence.
        verified, evidence_warnings = (
            self.evidence_service.verify_requirements(
                request_text,
                extracted.requirements
            )
        )

        # Combine AI recovery and evidence warnings.
        warnings = (
            self.ai_service.warnings
            + evidence_warnings
        )

        # Step 3: Identify additional missing decisions.
        requirements = (
            self.gap_service.detect_missing_requirements(
                request_text,
                verified
            )
        )

        # Step 4: Generate prioritised client questions.
        questions = (
            self.question_service.generate_questions(
                requirements
            )
        )

        # Step 5: Calculate requirement counts.
        summary = (
            self.brief_service.generate_summary(
                requirements
            )
        )

        # Step 6: Generate editable project brief.
        brief = (
            self.brief_service.generate_brief(
                requirements,
                questions
            )
        )

        # Step 7: Generate confirmed deliverables checklist.
        deliverables = (
            self.brief_service.generate_deliverables(
                requirements
            )
        )

        # Step 8: Return complete analysis response.
        return AnalysisResponse(
            success=True,
            original_request=request_text,
            requirements=requirements,
            summary=summary,
            project_brief=brief,
            deliverables_checklist=deliverables,
            client_questions=questions,
            warnings=warnings
        )
