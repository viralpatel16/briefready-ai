
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    app_name: str = "BriefReady AI"

    app_version: str = "1.0.0"

    ollama_host: str = "http://localhost:11434"

    ollama_model: str = "qwen3:1.7b"

    model_timeout: int = 120

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
