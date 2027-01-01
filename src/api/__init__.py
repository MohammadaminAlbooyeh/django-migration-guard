"""API key checks. The agent and the approver use different keys, so an agent
cannot approve its own requests."""

from __future__ import annotations

import hmac

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from src.config.settings import settings

_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def _check(supplied: str | None, expected: str) -> None:
    if not (
        supplied
        and expected
        and hmac.compare_digest(supplied.encode(), expected.encode())
    ):
        raise HTTPException(status_code=401, detail="Invalid API key")


def require_agent(key: str | None = Security(_header)) -> str:
    _check(key, settings.agent_api_key)
    return "agent"


def require_approver(key: str | None = Security(_header)) -> str:
    _check(key, settings.approver_api_key)
    return "approver"
