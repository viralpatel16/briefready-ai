from app.models.schemas import AnalysisResponse

from app.services.ai_service import AIService
from app.services.evidence_service import EvidenceService
from app.services.review_service import ReviewService
from app.services.gap_service import GapService
from app.services.question_service import QuestionService
from app.services.brief_service import BriefService


class AnalysisService:

    def __init__(self):

        self.ai_service = AIService()
        self.evidence_service = EvidenceService()
        self.review_service = ReviewService()
        self.gap_service = GapService()
        self.question_service = QuestionService()
        self.brief_service = BriefService()

    def analyze(
        self,
        request_text: str
    ) -> AnalysisResponse:

        extracted = self.ai_service.extract_requirements(
            request_text
        )

        verified, evidence_warnings = (
            self.evidence_service.verify_requirements(
                request_text,
                extracted.requirements
            )
        )

        reviewed, review_warnings = (
            self.review_service.review(
                request_text,
                verified
            )
        )

        warnings = (
            self.ai_service.warnings
            + evidence_warnings
            + review_warnings
        )

        requirements = (
            self.gap_service.detect_missing_requirements(
                request_text,
                reviewed
            )
        )

        questions = (
            self.question_service.generate_questions(
                requirements
            )
        )

        summary = (
            self.brief_service.generate_summary(
                requirements
            )
        )

        brief = (
            self.brief_service.generate_brief(
                requirements,
                questions
            )
        )

        deliverables = (
            self.brief_service.generate_deliverables(
                requirements
            )
        )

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