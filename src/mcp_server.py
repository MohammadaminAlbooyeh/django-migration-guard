"""MCP server over stdio. Run with `python -m src.mcp_server`.

Calls go through the same gateway as the HTTP API, and held requests are
approved through that API, so both must use the same DATABASE_URL.
"""

from __future__ import annotations

from typing import Any, Dict

from mcp.server.mcpserver import MCPServer

from src.database.connection import init_db
from src.services.tool_gateway import tool_gateway

server = MCPServer(
    "agent-gate",
    instructions=(
        "A result with status 'approval_required' has NOT been executed; "
        "a person must approve it."
    ),
)


@server.tool()
async def calculate(expression: str) -> Dict[str, Any]:
    """Evaluate an arithmetic expression."""
    return await tool_gateway.execute(
        "calculator", {"expression": expression}, requester="mcp"
    )


def main() -> None:
    init_db()
    server.run("stdio")


if __name__ == "__main__":
    main()
