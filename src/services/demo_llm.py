"""Offline stand-in for an LLM, so the demo runs without an API key. It only
picks the arithmetic out of a request. Replace choose_tool() with a real model
call, and keep the cost check in front of it."""

from __future__ import annotations

import re
from typing import Any, Dict, Optional, Tuple


def choose_tool(query: str) -> Optional[Tuple[str, Dict[str, Any]]]:
    candidates = [c.strip() for c in re.findall(r"[\d\s.+\-*/%()]+", query)]
    expression = max(candidates, key=len, default="")
    if not any(ch.isdigit() for ch in expression):
        return None
    return "calculator", {"expression": expression}
