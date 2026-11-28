"""Domain-specific exceptions for the agents module."""

from agentdrift.core.exceptions import NotFoundError, ValidationError


class AgentNotFoundError(NotFoundError):
    """Raised when an agent cannot be found by ID or name."""

    def __init__(self, identifier: str) -> None:
        super().__init__(f"Agent '{identifier}' not found", code="agent_not_found")


class RoleContractViolationError(ValidationError):
    """Raised when an action violates an agent's approved role contract."""

    def __init__(self, role: str, reason: str) -> None:
        super().__init__(
            f"Role contract violation for '{role}': {reason}",
            code="role_contract_violation",
        )
