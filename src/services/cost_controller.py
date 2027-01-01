from __future__ import annotations

from src.config.logger import logger
from src.config.settings import settings


class TokenBudgetExceededError(Exception):
    pass


class CostController:
    def count_tokens(self, text: str) -> int:
        # About 4 characters per token in English. Enough to stop a runaway
        # request, not accurate enough for billing.
        return (len(text) + 3) // 4

    def check_budget(self, prompt: str, max_tokens: int) -> None:
        total = self.count_tokens(prompt) + max_tokens
        if total > settings.max_tokens_per_request:
            logger.warning("Blocked LLM call of about %s tokens", total)
            raise TokenBudgetExceededError(
                f"Request would use ~{total} tokens, over the "
                f"per-request limit of {settings.max_tokens_per_request}"
            )


cost_controller = CostController()
