import json

import ollama
from pydantic import ValidationError

from app.config import settings
from app.models.schemas import ExtractionResult, Requirement
from app.utils.prompts import SYSTEM_PROMPT


class AIServiceError(RuntimeError):
    pass


class AIService:

    def __init__(self):

        self.client = ollama.Client(
            host=settings.ollama_host,
            timeout=settings.model_timeout
        )

        self.warnings = []
        self.attempt_count = 0

    @staticmethod
    def get_model_options(
        request_text: str,
        attempt: int = 0
    ) -> dict:

        request_size = len(
            request_text.encode("utf-8")
        )

        if request_size <= 500:

            context_size = 4096
            max_output = 1800

        elif request_size <= 5000:

            context_size = 8192
            max_output = 3000

        else:

            context_size = 16384
            max_output = 4096

        if attempt > 0:

            context_size = max(
                context_size,
                8192
            )

            max_output = max(
                max_output,
                3000
            )

        return {
            "temperature": 0.1,
            "num_ctx": context_size,
            "num_predict": max_output
        }

    def extract_requirements(
        self,
        request_text: str
    ) -> ExtractionResult:

        self.warnings = []
        self.attempt_count = 0

        schema = ExtractionResult.model_json_schema()

        requirement_schema = schema["$defs"]["Requirement"]

        requirement_schema["required"] = list(
            requirement_schema["properties"].keys()
        )

        base_messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": json.dumps({
                    "project_request": request_text
                }, ensure_ascii=False)
            }
        ]

        for attempt in range(2):

            self.attempt_count += 1

            messages = list(base_messages)

            if attempt > 0:

                messages.append({
                    "role": "user",
                    "content": (
                        "Return a complete valid JSON response. "
                        "Use concise descriptions and reasons. "
                        "Preserve exact source evidence. "
                        "Missing findings must have null evidence."
                    )
                })

            try:

                response = self.client.chat(
                    model=settings.ollama_model,
                    messages=messages,
                    format=schema,
                    stream=False,
                    think=False,
                    options=self.get_model_options(
                        request_text,
                        attempt
                    )
                )

            except Exception as exc:

                raise AIServiceError(
                    "Unable to communicate with Ollama."
                ) from exc

            content = response.message.content or ""

            # Fast path: the complete AI response is valid.

            try:

                return ExtractionResult.model_validate_json(
                    content
                )

            except ValidationError:

                pass

            # Partial recovery: avoid another expensive AI call
            # when usable, source-grounded findings already exist.

            try:

                recovered, warnings = (
                    self.recover_valid_requirements(content)
                )

            except AIServiceError:

                # Retry only when the response cannot
                # be recovered safely.

                if attempt == 0:
                    continue

                raise

            grounded_findings = [
                requirement
                for requirement in recovered.requirements
                if (
                    requirement.status in (
                        "Confirmed",
                        "Unclear"
                    )
                    and requirement.evidence
                    and requirement.evidence in request_text
                )
            ]

            if grounded_findings:

                self.warnings.extend(warnings)

                if warnings:

                    self.warnings.append(
                        "Partial AI response recovered without "
                        "regeneration. Some requirements may "
                        "need manual review."
                    )

                return recovered

            # No grounded findings were recovered.
            # Allow one additional extraction attempt.

            if attempt == 0:
                continue

            raise AIServiceError(
                "No reliable source-grounded findings "
                "were recovered from the AI response."
            )

        raise AIServiceError(
            "Requirement extraction failed."
        )

    @staticmethod
    def recover_valid_requirements(
        content: str
    ) -> tuple[ExtractionResult, list[str]]:

        try:

            data = json.loads(content)

        except json.JSONDecodeError as exc:

            raise AIServiceError(
                "AI returned malformed JSON."
            ) from exc

        if (
            not isinstance(data, dict)
            or set(data.keys()) != {"requirements"}
            or not isinstance(data["requirements"], list)
        ):

            raise AIServiceError(
                "AI returned an unexpected response structure."
            )

        valid_requirements = []
        warnings = []

        for item in data["requirements"]:

            try:

                requirement = Requirement.model_validate(item)

                valid_requirements.append(requirement)

            except ValidationError:

                title = (
                    str(item.get("title", "Unknown"))
                    if isinstance(item, dict)
                    else "Unknown"
                )

                warnings.append(
                    f"Rejected invalid AI finding: "
                    f"{title[:120]}"
                )

        if not valid_requirements:

            raise AIServiceError(
                "No structurally valid AI findings were produced."
            )

        return (
            ExtractionResult(
                requirements=valid_requirements
            ),
            warnings
        )