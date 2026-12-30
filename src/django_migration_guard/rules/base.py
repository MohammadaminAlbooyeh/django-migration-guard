"""Rule interface and the context a rule sees."""

from abc import ABC, abstractmethod

from django_migration_guard.models import Finding, Severity


class Context:
    def __init__(self, app_label, migration, state_before, state_after, new_models):
        self.app_label = app_label
        self.migration = migration
        self.state_before = state_before
        self.state_after = state_after
        self.new_models = new_models

    def has_existing_table(self, model_name):
        """False for tables created by this change and models Django keeps no table for."""
        key = (self.app_label, model_name.lower())
        if key in self.new_models:
            return False
        options = self.options(model_name)
        return options.get("managed", True) and not options.get("proxy", False)

    def options(self, model_name):
        model = self.state_before.models.get((self.app_label, model_name.lower()))
        return model.options if model else {}

    def field(self, state, model_name, field_name):
        """The resolved model field, with relations and column names filled in."""
        return state.apps.get_model(self.app_label, model_name)._meta.get_field(field_name)


class Rule(ABC):
    rule_id = ""
    severity = Severity.ERROR

    @abstractmethod
    def check(self, operation, context):
        """Return a Finding, or None if the operation is safe."""

    def finding(self, message, safer):
        return Finding(self.rule_id, message, self.severity, safer)
