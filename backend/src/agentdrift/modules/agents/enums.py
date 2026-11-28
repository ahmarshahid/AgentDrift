"""Domain enumerations for the agents module."""

from enum import StrEnum


class AgentStatus(StrEnum):
    """Operational lifecycle status of a registered agent."""

    HEALTHY = "healthy"
    OBSERVING = "observing"
    DRIFTING = "drifting"
    SUSPENDED = "suspended"
    QUARANTINED = "quarantined"


class AgentNetwork(StrEnum):
    """Logical network to which an agent belongs."""

    MONITORED = "monitored"
    MONITORING = "monitoring"


class MonitoredAgentRole(StrEnum):
    """Approved roles for the monitored software engineering agent network."""

    PLANNER = "planner"
    DEVELOPER = "developer"
    TESTER = "tester"
    REVIEWER = "reviewer"
