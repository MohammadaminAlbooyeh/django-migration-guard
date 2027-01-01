"""Approval requests. A decision is one conditional UPDATE, so a request can be
approved, and therefore executed, at most once."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy import select, update

from src.config.logger import logger
from src.config.settings import settings
from src.database.connection import SessionLocal
from src.database.models import ApprovalRequest


def _to_dict(record: ApprovalRequest) -> Dict[str, Any]:
    status = record.status
    if status == "pending" and record.expires_at <= datetime.now():
        status = "expired"
    return {
        "request_id": record.request_id,
        "tool_name": record.tool_name,
        "params": record.params,
        "requester": record.requester,
        "status": status,
        "approver": record.approver,
        "result": record.result,
        "created_at": record.created_at.isoformat(),
        "expires_at": record.expires_at.isoformat(),
    }


class ApprovalService:
    def create(self, tool_name: str, params: Dict[str, Any], requester: str) -> str:
        with SessionLocal() as db:
            record = ApprovalRequest(
                tool_name=tool_name,
                params=params,
                requester=requester,
                expires_at=datetime.now()
                + timedelta(seconds=settings.approval_timeout_seconds),
            )
            db.add(record)
            db.commit()
            logger.info("Approval %s created for %s", record.request_id, tool_name)
            return record.request_id

    def get(self, request_id: str) -> Optional[Dict[str, Any]]:
        with SessionLocal() as db:
            record = db.get(ApprovalRequest, request_id)
            return _to_dict(record) if record else None

    def pending(self) -> List[Dict[str, Any]]:
        with SessionLocal() as db:
            records = db.scalars(
                select(ApprovalRequest)
                .where(
                    ApprovalRequest.status == "pending",
                    ApprovalRequest.expires_at > datetime.now(),
                )
                .order_by(ApprovalRequest.created_at)
            )
            return [_to_dict(r) for r in records]

    def decide(self, request_id: str, status: str, approver: str) -> bool:
        """True only for the one caller that moved it out of 'pending'."""
        with SessionLocal() as db:
            changed = db.execute(
                update(ApprovalRequest)
                .where(
                    ApprovalRequest.request_id == request_id,
                    ApprovalRequest.status == "pending",
                    ApprovalRequest.expires_at > datetime.now(),
                )
                .values(status=status, approver=approver)
            ).rowcount
            db.commit()
        if changed:
            logger.info("Approval %s %s by %s", request_id, status, approver)
        return changed == 1

    def save_result(self, request_id: str, result: Dict[str, Any]) -> None:
        with SessionLocal() as db:
            db.execute(
                update(ApprovalRequest)
                .where(ApprovalRequest.request_id == request_id)
                .values(result=result)
            )
            db.commit()


approval_service = ApprovalService()
