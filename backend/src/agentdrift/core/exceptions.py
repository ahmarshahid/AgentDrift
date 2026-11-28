"""Base domain exceptions for AgentDrift."""


class AgentDriftError(Exception):
    """Base exception for all AgentDrift domain errors."""

    def __init__(self, message: str, *, code: str = "internal_error") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


class NotFoundError(AgentDriftError):
    """Raised when a requested resource does not exist."""

    def __init__(self, message: str, *, code: str = "not_found") -> None:
        super().__init__(message, code=code)


class ValidationError(AgentDriftError):
    """Raised when domain validation fails."""

    def __init__(self, message: str, *, code: str = "validation_error") -> None:
        super().__init__(message, code=code)


class ExternalServiceError(AgentDriftError):
    """Raised when an external dependency (DB, Redis, Coral, LLM) fails."""

    def __init__(self, message: str, *, code: str = "external_service_error") -> None:
        super().__init__(message, code=code)
