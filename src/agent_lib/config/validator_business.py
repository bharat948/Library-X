from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .schema import AgentConfig, MCPToolConfig


@dataclass
class ValidationIssue:
    severity: str  # ERROR, WARNING, INFO
    message: str


@dataclass
class ValidationResults:
    issues: List[ValidationIssue]

    def has_errors(self) -> bool:
        return any(i.severity == "ERROR" for i in self.issues)

    def format_errors(self) -> str:
        return "\n".join(i.message for i in self.issues if i.severity == "ERROR")


class ConfigValidator:
    def validate_all(self, config: AgentConfig) -> ValidationResults:
        issues: List[ValidationIssue] = []
        issues.extend(self._validate_tool_compatibility(config))
        issues.extend(self._validate_state_backend(config))
        issues.extend(self._validate_resource_limits(config))
        return ValidationResults(issues=issues)

    def _validate_tool_compatibility(self, config: AgentConfig) -> List[ValidationIssue]:
        issues: List[ValidationIssue] = []
        if config.type == "react" and len(config.tools) == 0:
            issues.append(ValidationIssue("WARNING", "ReAct agents typically require at least one tool"))
        return issues

    def _validate_state_backend(self, config: AgentConfig) -> List[ValidationIssue]:
        issues: List[ValidationIssue] = []
        if config.behavior.human_in_loop and config.state.type == "memory":
            issues.append(ValidationIssue("WARNING", "Human-in-loop generally benefits from persistent state"))
        if config.state.checkpointer and config.state.type == "memory":
            issues.append(ValidationIssue("WARNING", "Checkpointer with in-memory state will not persist across runs"))
        return issues

    def _validate_resource_limits(self, config: AgentConfig) -> List[ValidationIssue]:
        issues: List[ValidationIssue] = []
        mi = config.behavior.max_iterations
        if not (1 <= mi <= 100):
            issues.append(ValidationIssue("ERROR", "behavior.max_iterations must be between 1 and 100"))
        ts = config.behavior.timeout_seconds
        if ts is not None and not (60 <= ts <= 3600):
            issues.append(ValidationIssue("WARNING", "behavior.timeout_seconds should be between 60 and 3600 for typical ops"))
        # Basic MCP check
        for t in config.tools:
            if isinstance(t, MCPToolConfig) and not t.gateway_url:
                issues.append(ValidationIssue("ERROR", "MCP tool requires a non-empty gateway_url"))
        return issues


