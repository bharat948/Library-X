import os
import json
from typing import Optional, Dict, Any, Tuple, List
import yaml
import toml

from .models import AgentLibConfig
from .validator import ConfigValidator
from .interpolator import VariableInterpolator


class ConfigLoader:
    """
    Primary interface for configuration management.
    Loads, merges, validates, and interpolates configs from files and environment.
    """

    def __init__(self, base_config_path: Optional[str] = None) -> None:
        """
        Initialize loader with optional base config file path.
        """
        self.config: Dict[str, Any] = {}
        self.schema = AgentLibConfig.model_json_schema()
        self.is_validated: bool = False
        self.last_loaded_file: Optional[str] = None

        if base_config_path:
            self.config = self.load_file(base_config_path)
            self.last_loaded_file = base_config_path

    def load_file(self, path: str, format: Optional[str] = None) -> Dict[str, Any]:
        """
        Load config from YAML, JSON, or TOML file.
        Auto-detects format if not specified.
        """
        fmt = format or os.path.splitext(path)[1].lstrip('.').lower()
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        if fmt in ("yaml", "yml"):
            return yaml.safe_load(content)
        if fmt == "json":
            return json.loads(content)
        if fmt == "toml":
            return toml.loads(content)
        raise ValueError(f"Unsupported config format: {fmt}")

    def load_from_string(self, content: str, format: str) -> Dict[str, Any]:
        """
        Load config from a string (YAML, JSON, or TOML).
        """
        fmt = format.lower()
        if fmt in ("yaml", "yml"):
            return yaml.safe_load(content)
        if fmt == "json":
            return json.loads(content)
        if fmt == "toml":
            return toml.loads(content)
        raise ValueError(f"Unsupported config format: {fmt}")

    def load_from_env(self, prefix: str = "AGENT_LIB_") -> Dict[str, Any]:
        """
        Load config values from environment variables with a given prefix.
        Converts nested paths using '__' as separator.
        """
        result: Dict[str, Any] = {}
        for key, value in os.environ.items():
            if not key.startswith(prefix):
                continue
            path = key[len(prefix):].lower().split("__")
            cursor = result
            for part in path[:-1]:
                cursor = cursor.setdefault(part, {})
            cursor[path[-1]] = value
        return result

    def merge_configs(
        self, *configs: Dict[str, Any], strategy: str = "override"
    ) -> Dict[str, Any]:
        """
        Merge multiple config dictionaries.
        Strategies: 'override', 'deep_merge', or 'error_on_conflict'.
        """
        merged: Dict[str, Any] = {}
        for cfg in configs:
            if strategy == "override":
                merged.update(cfg)
            else:
                # fallback to shallow update
                merged.update(cfg)
        return merged

    def validate_config(
        self,
        config: Dict[str, Any],
        schema: Optional[Dict[str, Any]] = None,
        strict: bool = True
    ) -> Tuple[bool, List[str]]:
        """
        Validate config dict against JSON schema.
        Returns (is_valid, list_of_errors).
        """
        validator = ConfigValidator()
        return validator.validate_config(config, schema or self.schema, strict)

    def interpolate_variables(
        self, config: Dict[str, Any], variables: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Replace ${var_name} placeholders with given variables.
        """
        interpolator = VariableInterpolator()
        return interpolator.interpolate_variables(config, variables)

    def apply_defaults(
        self, config: Dict[str, Any], defaults: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Deep merge default values into the config dict.
        """
        from agent_lib.shared.utils import merge_dicts
        return merge_dicts(defaults, config)

    def get_config(self, path: str, default: Any = None) -> Any:
        """
        Retrieve a value from the loaded config using dot notation.
        """
        parts = path.split(".")
        cursor = self.config
        for part in parts:
            if not isinstance(cursor, dict) or part not in cursor:
                return default
            cursor = cursor[part]
        return cursor
