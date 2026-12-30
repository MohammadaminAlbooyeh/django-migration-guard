"""Rule interface and registry."""

from abc import ABC, abstractmethod


class Rule(ABC):
    rule_id = ""
    severity = None

    @abstractmethod
    def check(self, migration, operation):
        ...


REGISTRY = []
