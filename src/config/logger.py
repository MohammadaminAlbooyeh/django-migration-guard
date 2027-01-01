from __future__ import annotations

import logging
import sys

from src.config.settings import settings


def _setup() -> logging.Logger:
    log = logging.getLogger("agent_gate")
    if not log.handlers:
        # stderr, because stdout carries the protocol in the MCP server.
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        )
        log.addHandler(handler)
    log.setLevel(settings.log_level.upper())
    return log


logger = _setup()
