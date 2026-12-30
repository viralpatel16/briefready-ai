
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

    def extract_requirements(
        self,
        request_text: str
    ) -> ExtractionResult:

        self.warnings = []

        schema = ExtractionResult.model_json_schema()

        requirement_schema = schema["$defs"]["Requirement"]

        requirement_schema["required"] = list(
            requirement_schema["properties"].keys()
        )

        messages = [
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

            try:

                response = self.client.chat(
                    model=settings.ollama_model,
                    messages=messages,
                    format=schema,
                    stream=False,
                    think=False,
                    options={
                        "temperature": 0.1,
                        "num_ctx": 8192,
                        "num_predict": 3000
                    }
                )

            except Exception as exc:

                raise AIServiceError(
                    "Unable to communicate with Ollama."
                ) from exc

            content = response.message.content or ""

            try:

                result = ExtractionResult.model_validate_json(
                    content
                )

                return result

            except ValidationError as exc:

                # If retry also fails, preserve only structurally
                # valid findings and reject invalid findings.
                if attempt == 1:

                    recovered, warnings = (
                        self.recover_valid_requirements(content)
                    )

                    self.warnings.extend(warnings)

                    return recovered

                errors = [
                    {
                        "field": list(error["loc"]),
                        "message": error["msg"]
                    }
                    for error in exc.errors()
                ]

                messages.append({
                    "role": "assistant",
                    "content": content
                })

                messages.append({
                    "role": "user",
                    "content": (
                        "Correct the validation errors below. "
                        "Return the complete corrected JSON. "
                        "Never invent source evidence. "
                        "If a decision is not mentioned at all, "
                        "classify it as Missing with null evidence. "
                        "Confirmed and Unclear findings must "
                        "contain exact original evidence.\n"
                        + json.dumps(errors)
                    )
                })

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
