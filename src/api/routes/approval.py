from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException

from src.api import require_approver
from src.services.approval_service import approval_service
from src.services.tool_gateway import tool_gateway

router = APIRouter(prefix="/api/v1/approval", tags=["approval"])


def _decide(request_id: str, status: str, approver: str) -> Dict[str, Any]:
    if not approval_service.decide(request_id, status, approver):
        if approval_service.get(request_id) is None:
            raise HTTPException(status_code=404, detail="Request not found")
        raise HTTPException(status_code=409, detail="Request is no longer pending")
    return approval_service.get(request_id)


@router.get("/requests", dependencies=[Depends(require_approver)])
def list_pending() -> Dict[str, Any]:
    return {"requests": approval_service.pending()}


@router.post("/requests/{request_id}/approve")
async def approve(
    request_id: str, approver: str = Depends(require_approver)
) -> Dict[str, Any]:
    record = _decide(request_id, "approved", approver)
    result = await tool_gateway.run(record["tool_name"], record["params"])
    approval_service.save_result(request_id, result)
    return {**record, "result": result}


@router.post("/requests/{request_id}/reject")
def reject(
    request_id: str, approver: str = Depends(require_approver)
) -> Dict[str, Any]:
    return _decide(request_id, "rejected", approver)
