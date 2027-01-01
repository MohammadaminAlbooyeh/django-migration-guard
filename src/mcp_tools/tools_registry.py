from __future__ import annotations

from typing import Dict

from src.mcp_tools.base import BaseTool
from src.mcp_tools.calculator_tool import CalculatorTool


class ToolsRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, BaseTool] = {}
        self.register(CalculatorTool())

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' not found")
        return self._tools[name]


tools_registry = ToolsRegistry()
