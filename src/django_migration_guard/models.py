"""Core data models."""

from dataclasses import dataclass
from enum import IntEnum


class Severity(IntEnum):
    WARNING = 1
    ERROR = 2


@dataclass
class Finding:
    rule_id: str
    message: str
    severity: Severity
    migration: str
    operation: str
    safer: str
    line: int = 0
