class AgentLibError(Exception):
    """
    Base exception for all errors in the Agent Library.
    """
    def __init__(self, message: str, error_code: str = None, details: dict = None):
        super().__init__(message)
        self.error_code = error_code
        self.details = details or {}

    def to_dict(self) -> dict:
        """
        Convert exception details to a dictionary.
        """
        return {
            "error": {
                "code": self.error_code,
                "message": str(self),
                "details": self.details,
            }
        }


class ConfigError(AgentLibError):
    """
    Raised when configuration loading or validation fails.
    """
    pass


class VariableInterpolationError(ConfigError):
    """
    Raised when variable interpolation fails (e.g., undefined variable or circular reference).
    """
    pass


class CircularReferenceError(VariableInterpolationError):
    """
    Raised when a circular variable reference is detected during interpolation.
    """
    pass
