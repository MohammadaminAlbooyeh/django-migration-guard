from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from src.api import require_agent
from src.services.approval_service import approval_service
from src.services.cost_controller import TokenBudgetExceededError, cost_controller
from src.services.demo_llm import choose_tool
from src.services.tool_gateway import tool_gateway

router = APIRouter(prefix="/api/v1/agent", tags=["agent"])

_REPLY_TOKENS = 500


class AgentRequest(BaseModel):
    query: str = Field(min_length=1, max_length=100_000)
    # Can only add an approval step, never remove one.
    require_approval: bool = False


@router.post("/execute")
async def execute(
    body: AgentRequest, requester: str = Depends(require_agent)
) -> Dict[str, Any]:
    try:
        cost_controller.check_budget(body.query, _REPLY_TOKENS)
    except TokenBudgetExceededError as e:
        raise HTTPException(status_code=413, detail=str(e))

    choice = choose_tool(body.query)
    if choice is None:
        raise HTTPException(
            status_code=422, detail="The demo LLM only understands arithmetic"
        )
    tool_name, params = choice
    return await tool_gateway.execute(
        tool_name, params, requester, force_approval=body.require_approval
    )


@router.get("/requests/{request_id}", dependencies=[Depends(require_agent)])
def request_status(request_id: str) -> Dict[str, Any]:
    """Lets the agent collect the result once a person has decided."""
    record = approval_service.get(request_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Request not found")
    return record
