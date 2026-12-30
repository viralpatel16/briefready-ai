import json

import httpx
import ollama

from pydantic import ValidationError

from app.config import settings
from app.models.schemas import ExtractionResult, Requirement
from app.utils.prompts import SYSTEM_PROMPT


class AIServiceError(RuntimeError):
    pass


class AIService:

    def __init__(self):

        self.client = None

        if settings.ai_provider == "ollama":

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

            context_size = max(context_size, 8192)
            max_output = max(max_output, 3000)

        return {
            "temperature": 0.1,
            "num_ctx": context_size,
            "num_predict": max_output
        }

    @staticmethod
    def get_groq_schema() -> dict:

        schema = Requirement.model_json_schema()

        def normalize(value):

            if isinstance(value, list):
                return [
                    normalize(item)
                    for item in value
                ]

            if not isinstance(value, dict):
                return value

            result = {}

            for key, item in value.items():

                if key in (
                    "default",
                    "title",
                    "minLength",
                    "maxLength"
                ):
                    continue

                if key == "properties":

                    result[key] = {
                        name: normalize(field)
                        for name, field in item.items()
                    }

                else:

                    result[key] = normalize(item)

            if result.get("type") == "object":

                result["additionalProperties"] = False

                result["required"] = list(
                    result.get("properties", {}).keys()
                )

            return result

        return {
            "type": "object",
            "properties": {
                "requirements": {
                    "type": "array",
                    "items": normalize(schema)
                }
            },
            "required": ["requirements"],
            "additionalProperties": False
        }

    def request_ollama(
        self,
        messages: list,
        request_text: str,
        attempt: int
    ) -> str:

        schema = ExtractionResult.model_json_schema()

        requirement_schema = schema["$defs"]["Requirement"]

        requirement_schema["required"] = list(
            requirement_schema["properties"].keys()
        )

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

            return response.message.content or ""

        except Exception as exc:

            raise AIServiceError(
                "Unable to communicate with Ollama."
            ) from exc

    def request_groq(
        self,
        messages: list,
        request_text: str,
        attempt: int
    ) -> str:

        api_key = settings.groq_api_key.get_secret_value()

        if not api_key.strip():

            raise AIServiceError(
                "Groq API key is not configured."
            )

        max_tokens = self.get_model_options(
            request_text,
            attempt
        )["num_predict"]

        payload = {
            "model": settings.groq_model,
            "messages": messages,
            "temperature": 0.1,
            "reasoning_effort": "low",
            "stream": False,

            "max_completion_tokens": max(
                max_tokens,
                3000
            ),

            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "briefready_extraction",
                    "strict": True,
                    "schema": self.get_groq_schema()
                }
            }
        }

        try:

            response = httpx.post(
                "https://api.groq.com/openai/v1/chat/completions",

                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },

                json=payload,
                timeout=settings.groq_timeout
            )

            response.raise_for_status()

            data = response.json()

            content = data["choices"][0]["message"]["content"]

            if not isinstance(content, str):

                raise AIServiceError(
                    "Groq returned an empty or invalid response."
                )

            return content

        except httpx.TimeoutException as exc:

            raise AIServiceError(
                "Groq response timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:

            status_code = exc.response.status_code

            if status_code == 429:

                message = "Groq API rate limit reached."

            elif status_code in (401, 403):

                message = "Groq API authentication failed."

            else:

                message = (
                    f"Groq API request failed. "
                    f"HTTP status: {status_code}"
                )

            raise AIServiceError(message) from exc

        except httpx.RequestError as exc:

            raise AIServiceError(
                "Unable to connect to Groq."
            ) from exc

        except (
            ValueError,
            KeyError,
            IndexError,
            TypeError
        ) as exc:

            raise AIServiceError(
                "Groq returned an unexpected response."
            ) from exc

    def extract_requirements(
        self,
        request_text: str
    ) -> ExtractionResult:

        self.warnings = []
        self.attempt_count = 0

        base_messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": json.dumps(
                    {"project_request": request_text},
                    ensure_ascii=False
                )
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

            # Select the configured AI provider

            if settings.ai_provider == "groq":

                content = self.request_groq(
                    messages,
                    request_text,
                    attempt
                )

            else:

                content = self.request_ollama(
                    messages,
                    request_text,
                    attempt
                )

            # Complete structured response validation

            try:

                return ExtractionResult.model_validate_json(
                    content
                )

            except ValidationError:

                pass

            # Recover structurally valid findings

            try:

                recovered, warnings = (
                    self.recover_valid_requirements(content)
                )

            except AIServiceError:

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

                requirement = Requirement.model_validate(
                    item
                )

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