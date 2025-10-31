from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, Optional


_ENV_PATTERN = re.compile(r"\$\{([^}:]+)(?::-(.*?))?\}")


class ConfigResolver:
    def __init__(
        self,
        env_source: Optional[Dict[str, str]] = None,
        base_path: Optional[Path] = None,
        allow_missing: bool = False,
    ) -> None:
        self.env = env_source if env_source is not None else dict(os.environ)
        self.base_path = Path(base_path) if base_path else None
        self.allow_missing = allow_missing

    def resolve(self, config_dict: Dict[str, Any]) -> Dict[str, Any]:
        def _resolve_value(value: Any) -> Any:
            if isinstance(value, str):
                return self._resolve_env_in_string(value)
            if isinstance(value, dict):
                return {k: _resolve_value(v) for k, v in value.items()}
            if isinstance(value, list):
                return [_resolve_value(v) for v in value]
            return value

        return _resolve_value(config_dict)

    def _resolve_env_in_string(self, s: str) -> str:
        def _sub(match: re.Match[str]) -> str:
            var = match.group(1)
            default = match.group(2)
            if var in self.env:
                return str(self.env[var])
            if default is not None:
                return str(default)
            if self.allow_missing:
                return ""
            raise KeyError(f"Missing required environment variable: {var}")

        return _ENV_PATTERN.sub(_sub, s)


