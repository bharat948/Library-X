import re
from typing import Any, Dict


class VariableInterpolator:
    """
    Replace ${var_name} placeholders in configuration dictionaries.
    Supports nested dictionaries and lists, with circular reference detection.
    """

    _pattern = re.compile(r"\$\{([^}]+)\}")

    def interpolate_variables(
        self,
        config: Dict[str, Any],
        variables: Dict[str, Any],
        _seen: set = None
    ) -> Dict[str, Any]:
        """
        Recursively interpolate variables in the config dict.

        Args:
            config: The configuration dictionary.
            variables: Mapping of variable names to values.
            _seen: Internal set to detect circular references.

        Returns:
            A new dict with all placeholders replaced.
        """
        if _seen is None:
            _seen = set()

        def _replace(value: Any):
            if isinstance(value, str):
                def _sub(match):
                    key = match.group(1)
                    if key in _seen:
                        raise ValueError(f"Circular reference detected for '{key}'")
                    if key not in variables:
                        raise KeyError(f"Variable '{key}' not provided")
                    _seen.add(key)
                    replacement = variables[key]
                    replaced = _replace(replacement)
                    _seen.remove(key)
                    return str(replaced)
                return self._pattern.sub(_sub, value)
            if isinstance(value, dict):
                return {k: _replace(v) for k, v in value.items()}
            if isinstance(value, list):
                return [_replace(item) for item in value]
            return value

        return _replace(config)
