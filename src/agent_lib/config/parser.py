from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

import toml
import yaml

from .resolver import ConfigResolver
from .schema import AgentConfig


class ConfigParser:
    def __init__(
        self,
        env_file: Optional[Path] = None,
        strict_env: bool = True,
    ) -> None:
        self.strict_env = strict_env
        self.env = self._load_env_file(env_file) if env_file else dict(os.environ)

    def _load_env_file(self, env_path: Path) -> Dict[str, str]:
        env: Dict[str, str] = dict(os.environ)
        try:
            text = Path(env_path).read_text(encoding="utf-8")
        except FileNotFoundError:
            return env
        for line in text.splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            if "=" not in s:
                continue
            k, v = s.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
        return env

    def load_from_file(self, path: str | Path) -> AgentConfig:
        p = Path(path)
        fmt = p.suffix.lower().lstrip(".")
        raw = self._load_raw_from_file(p, fmt)
        resolved = self._resolve(raw, base_path=p.parent)
        return AgentConfig.model_validate(resolved)

    def _load_raw_from_file(self, p: Path, fmt: str) -> Dict[str, Any]:
        content = p.read_text(encoding="utf-8")
        if fmt in ("yaml", "yml"):
            return yaml.safe_load(content) or {}
        if fmt == "json":
            return json.loads(content)
        if fmt == "toml":
            return toml.loads(content)
        raise ValueError(f"Unsupported config format: {fmt}")

    def load_from_dict(self, data: Dict[str, Any]) -> AgentConfig:
        resolved = self._resolve(data, base_path=None)
        return AgentConfig.model_validate(resolved)

    def load_from_string(self, content: str, format: str) -> AgentConfig:
        fmt = format.lower()
        if fmt in ("yaml", "yml"):
            raw = yaml.safe_load(content) or {}
        elif fmt == "json":
            raw = json.loads(content)
        elif fmt == "toml":
            raw = toml.loads(content)
        else:
            raise ValueError(f"Unsupported config format: {fmt}")
        resolved = self._resolve(raw, base_path=None)
        return AgentConfig.model_validate(resolved)

    def _resolve(self, data: Dict[str, Any], base_path: Optional[Path]) -> Dict[str, Any]:
        resolver = ConfigResolver(env_source=self.env, base_path=base_path, allow_missing=not self.strict_env)
        return resolver.resolve(data)


def load_config(path: str | Path) -> AgentConfig:
    return ConfigParser().load_from_file(path)


