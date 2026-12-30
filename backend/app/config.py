from typing import Literal

from pydantic import SecretStr
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class Settings(BaseSettings):

    app_name: str = "BriefReady AI"
    app_version: str = "1.0.0"

    # AI provider
    ai_provider: Literal["ollama", "groq"] = "ollama"

    # Local Ollama configuration
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "qwen3:4b"
    model_timeout: int = 120

    # Groq cloud configuration
    groq_api_key: SecretStr = SecretStr("")
    groq_model: str = "openai/gpt-oss-20b"
    groq_timeout: int = 45

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()