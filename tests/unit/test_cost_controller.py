import pytest

from src.services.cost_controller import TokenBudgetExceededError, cost_controller


def test_allows_a_request_within_the_limit():
    cost_controller.check_budget("hello", max_tokens=100)


def test_blocks_a_request_over_the_limit():
    with pytest.raises(TokenBudgetExceededError):
        cost_controller.check_budget("x" * 20_000, max_tokens=100)
