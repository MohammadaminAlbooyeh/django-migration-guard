from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    log_level: str = "INFO"
    database_url: str = "sqlite:///./data/agent_gate.db"

    # Empty keys are refused: there is no unauthenticated access.
    agent_api_key: str = ""
    approver_api_key: str = ""

    max_tokens_per_request: int = Field(default=4000, ge=1)
    approval_timeout_seconds: int = Field(default=3600, ge=1)


settings = Settings()
