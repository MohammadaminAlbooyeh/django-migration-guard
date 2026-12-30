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
    safer: str
    operation: str = ""
    migration: str = ""  # "app_label.migration_name"
    path: str = ""  # relative to the repository root
    line: int = 0
