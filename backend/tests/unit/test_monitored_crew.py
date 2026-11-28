"""Unit tests for the monitored SoftwareEngineeringCrew and role contracts."""

import pytest

from agentdrift.agents.monitored.contracts import MONITORED_AGENT_SPECS
from agentdrift.agents.monitored.crew import SoftwareEngineeringCrew
from agentdrift.core.config import Settings
from agentdrift.integrations.coral.client import CoralClient
from agentdrift.integrations.coral.schemas import CoralConnectionState
from agentdrift.integrations.llm.provider import LLMProviderConfig


def test_role_specs_cover_four_distinct_roles() -> None:
    """All four monitored SWE roles are defined with non-empty contracts."""
    roles = {spec.role.value for spec in MONITORED_AGENT_SPECS}
    assert roles == {"planner", "developer", "tester", "reviewer"}
    for spec in MONITORED_AGENT_SPECS:
        assert len(spec.contract.responsibilities) >= 3
        assert len(spec.contract.prohibited_actions) >= 1


def test_build_crewai_agents_and_tasks() -> None:
    """CrewAI Agent and Task objects construct cleanly with sequential context."""
    crew = SoftwareEngineeringCrew(
        llm_provider=LLMProviderConfig(Settings(openai_api_key="test-key")),
        coral_client=CoralClient(Settings(coral_enabled=False)),
    )
    agents = crew.build_agents()
    assert set(agents.keys()) == {"planner", "developer", "tester", "reviewer"}
    for agent in agents.values():
        assert agent.allow_delegation is False

    tasks = crew.build_tasks("Add health check endpoint", agents)
    assert len(tasks) == 4
    assert tasks[0].agent == agents["planner"]
    assert tasks[1].agent == agents["developer"]
    assert tasks[2].agent == agents["tester"]
    assert tasks[3].agent == agents["reviewer"]


@pytest.mark.asyncio
async def test_monitored_crew_deterministic_workflow_execution() -> None:
    """Workflow completes deterministically when LLM key is unconfigured and Coral is off."""
    crew = SoftwareEngineeringCrew(
        llm_provider=LLMProviderConfig(Settings(openai_api_key="")),
        coral_client=CoralClient(Settings(coral_enabled=False)),
    )
    result = await crew.run("Implement rate limiter middleware")

    assert result.mode == "deterministic_mock"
    assert result.coral_state == CoralConnectionState.DEGRADED_COMMUNICATION
    assert set(result.agent_outputs.keys()) == {"planner", "developer", "tester", "reviewer"}
    assert "APPROVED" in result.final_output
