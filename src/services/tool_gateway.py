"""The single way tools are executed. The agent endpoint and the MCP server both
come through here, so the approval policy cannot be skipped."""

from __future__ import annotations

from typing import Any, Dict

from src.mcp_tools.tools_registry import tools_registry
from src.services.approval_service import approval_service

# Tools that may run without a person. Anything not listed, including tools you
# add later, needs approval.
SAFE_TOOLS = {"calculator"}


def requires_approval(tool_name: str) -> bool:
    return tool_name not in SAFE_TOOLS


class ToolGateway:
    async def execute(
        self,
        tool_name: str,
        params: Dict[str, Any],
        requester: str,
        force_approval: bool = False,
    ) -> Dict[str, Any]:
        tools_registry.get(tool_name)  # KeyError for unknown tools
        if force_approval or requires_approval(tool_name):
            request_id = approval_service.create(tool_name, params, requester)
            return {
                "tool": tool_name,
                "status": "approval_required",
                "approval_request_id": request_id,
            }
        return await self.run(tool_name, params)

    async def run(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """No policy check: only for safe or already approved calls."""
        return await tools_registry.get(tool_name).execute(**params)


tool_gateway = ToolGateway()
