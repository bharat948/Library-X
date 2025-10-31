from __future__ import annotations

from typing import List, Optional

from agent_lib.shared.exceptions import ConfigError as _BaseConfigError


class ConfigError(_BaseConfigError):
    pass


class ConfigParseError(ConfigError):
    pass


class YAMLParseError(ConfigParseError):
    pass


class JSONParseError(ConfigParseError):
    pass


class ConfigValidationError(ConfigError):
    def __init__(
        self,
        message: str,
        field_path: Optional[str] = None,
        suggestions: Optional[List[str]] = None,
    ) -> None:
        super().__init__(message)
        self.field_path = field_path
        self.suggestions = suggestions or []

    def __str__(self) -> str:
        msg = "Configuration validation failed"
        if self.field_path:
            msg += f" at '{self.field_path}'"
        msg += f": {self.args[0]}"
        if self.suggestions:
            msg += "\n\nSuggestions:\n" + "\n".join(f"  - {s}" for s in self.suggestions)
        return msg


class ConfigResolutionError(ConfigError):
    pass


class EnvironmentVariableError(ConfigResolutionError):
    pass


class FileIncludeError(ConfigResolutionError):
    pass


class CircularReferenceError(ConfigResolutionError):
    pass


class ConfigNotFoundError(ConfigError):
    pass


