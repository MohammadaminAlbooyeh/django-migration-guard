from __future__ import annotations

import ast
import math
import operator
from typing import Any, Callable, Dict

from src.mcp_tools.base import BaseTool

_OPERATORS: Dict[type, Callable[..., float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


class CalculatorTool(BaseTool):
    """Arithmetic without eval(): only numbers and the operators above."""

    name = "calculator"
    description = "Evaluate an arithmetic expression"

    async def execute(self, **kwargs: Any) -> Dict[str, Any]:
        expression = str(kwargs.get("expression", ""))
        try:
            result = self._eval(ast.parse(expression.strip(), mode="eval").body)
            # inf and complex numbers cannot be returned as JSON.
            if not isinstance(result, float) or not math.isfinite(result):
                raise ValueError("Result is not a finite real number")
        except Exception as e:
            return {"tool": self.name, "expression": expression, "error": str(e)}
        return {"tool": self.name, "expression": expression, "result": result}

    def _eval(self, node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
            return _OPERATORS[type(node.op)](self._eval(node.operand))
        if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
            return _OPERATORS[type(node.op)](
                self._eval(node.left), self._eval(node.right)
            )
        raise ValueError(f"Unsupported expression: {type(node).__name__}")

    def get_schema(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
            },
        }
