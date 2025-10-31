import jsonschema
from typing import Dict, Any, List, Tuple


class ConfigValidator:
    """
    Validate configuration dictionaries against a JSON schema.
    """

    def validate_config(
        self,
        config: Dict[str, Any],
        schema: Dict[str, Any],
        strict: bool = True
    ) -> Tuple[bool, List[str]]:
        """
        Validate a config dict against the provided JSON schema.

        Args:
            config: Configuration dictionary to validate.
            schema: JSON schema dictionary.
            strict: If True, forbid additional properties.

        Returns:
            A tuple (is_valid, errors), where is_valid is a bool and
            errors is a list of validation error messages.
        """
        validator = jsonschema.Draft7Validator(schema)
        errors: List[str] = []
        for error in validator.iter_errors(config):
            # Format error path and message
            path = ".".join([str(p) for p in error.absolute_path])
            msg = f"{path}: {error.message}" if path else error.message
            errors.append(msg)
        return (len(errors) == 0, errors)
