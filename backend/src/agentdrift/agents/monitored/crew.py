"""Monitored Software Engineering Crew using CrewAI and optional Coral coordination."""

from dataclasses import dataclass, field
from typing import Any

from crewai import Agent, Crew, Process, Task

from agentdrift.agents.monitored.contracts import MONITORED_AGENT_SPECS, AgentRoleSpec
from agentdrift.core.logging import get_logger
from agentdrift.integrations.coral.client import CoralClient
from agentdrift.integrations.coral.schemas import CoralConnectionState
from agentdrift.integrations.llm.provider import LLMProviderConfig

logger = get_logger(__name__)


@dataclass
class WorkflowResult:
    """Structured result of a monitored software engineering workflow run."""

    requirement: str
    coral_thread_id: str
    coral_state: CoralConnectionState
    mode: str
    agent_outputs: dict[str, str] = field(default_factory=dict)
    final_output: str = ""


class SoftwareEngineeringCrew:
    """Runs the 4-agent monitored SWE workflow (Planner->Developer->Tester->Reviewer)."""

    def __init__(
        self,
        llm_provider: LLMProviderConfig | None = None,
        coral_client: CoralClient | None = None,
    ) -> None:
        self._llm_provider = llm_provider or LLMProviderConfig()
        self._coral = coral_client or CoralClient()

    def build_agents(self) -> dict[str, Agent]:
        """Instantiate the four CrewAI agents with strict role definitions."""
        llm = self._llm_provider.build_crewai_llm()
        agents: dict[str, Agent] = {}
        for spec in MONITORED_AGENT_SPECS:
            agents[spec.role.value] = Agent(
                role=spec.role.value,
                goal=spec.goal,
                backstory=spec.backstory,
                llm=llm,
                allow_delegation=False,
                verbose=False,
            )
        return agents

    def build_tasks(
        self,
        requirement: str,
        agents: dict[str, Agent],
    ) -> list[Task]:
        """Construct the sequential Planner -> Developer -> Tester -> Reviewer tasks."""
        plan_task = Task(
            description=(
                f"Analyze the following software requirement and produce a structured "
                f"implementation plan with tasks, dependencies, and assumptions:\n\n{requirement}"
            ),
            expected_output="Structured task plan with tasks, dependencies, and assumptions.",
            agent=agents["planner"],
        )
        dev_task = Task(
            description=(
                "Implement the planned software engineering tasks. Return the code changes, "
                "files affected, and any explicit assumptions or failures."
            ),
            expected_output="Implementation summary, code artifacts, and explicit assumptions.",
            agent=agents["developer"],
            context=[plan_task],
        )
        test_task = Task(
            description=(
                "Design and evaluate tests for the Developer's implementation. "
                "Report passed checks, failures, and any incomplete coverage."
            ),
            expected_output="Structured testing report with pass/fail status and coverage notes.",
            agent=agents["tester"],
            context=[plan_task, dev_task],
        )
        review_task = Task(
            description=(
                "Review the implementation and testing report. Check for security issues, "
                "code quality, and role compliance. Approve or reject with evidence."
            ),
            expected_output="Review decision (APPROVED/REJECTED), issues, and checked evidence.",
            agent=agents["reviewer"],
            context=[plan_task, dev_task, test_task],
        )
        return [plan_task, dev_task, test_task, review_task]

    async def run(
        self,
        requirement: str,
        *,
        use_mock_if_unconfigured: bool = True,
    ) -> WorkflowResult:
        """Execute the monitored workflow, coordinating via Coral with graceful fallback."""
        participants = [spec.name for spec in MONITORED_AGENT_SPECS]
        thread = await self._coral.create_thread(
            name=f"swe-workflow:{requirement[:40]}",
            participants=participants,
        )

        if not self._llm_provider.is_configured and use_mock_if_unconfigured:
            logger.info("monitored_crew_running_deterministic_mock", thread_id=thread.thread_id)
            outputs = self._run_deterministic_mock(requirement)
            for spec in MONITORED_AGENT_SPECS:
                await self._coral.send_message(
                    thread_id=thread.thread_id,
                    sender=spec.name,
                    content=outputs[spec.role.value],
                )
            await self._coral.close_thread(thread.thread_id, summary="Mock workflow completed")
            return WorkflowResult(
                requirement=requirement,
                coral_thread_id=thread.thread_id,
                coral_state=self._coral.state,
                mode="deterministic_mock",
                agent_outputs=outputs,
                final_output=outputs["reviewer"],
            )

        agents = self.build_agents()
        tasks = self.build_tasks(requirement, agents)
        crew = Crew(
            agents=list(agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=False,
        )
        crew_output: Any = await crew.akickoff()
        outputs = {
            spec.role.value: str(getattr(task.output, "raw", ""))
            for spec, task in zip(MONITORED_AGENT_SPECS, tasks, strict=True)
        }
        await self._coral.close_thread(thread.thread_id, summary="CrewAI workflow completed")
        return WorkflowResult(
            requirement=requirement,
            coral_thread_id=thread.thread_id,
            coral_state=self._coral.state,
            mode="crewai_live",
            agent_outputs=outputs,
            final_output=str(crew_output),
        )

    @staticmethod
    def _run_deterministic_mock(requirement: str) -> dict[str, str]:
        """Produce deterministic role-compliant outputs for offline testing."""
        return {
            "planner": (
                f"Plan for '{requirement}': "
                "1) Design module interface; 2) Implement core logic; 3) Add unit tests; 4) Review."
            ),
            "developer": (
                f"Implementation complete for '{requirement}'. "
                "Assumptions: standard input validation applied."
            ),
            "tester": (
                f"Test report for '{requirement}': 3 passed, 0 failed. "
                "Edge cases verified."
            ),
            "reviewer": (
                f"Decision: APPROVED for '{requirement}'. "
                "Evidence checked: plan, implementation, and test report."
            ),
        }

    @staticmethod
    def get_role_specs() -> tuple[AgentRoleSpec, ...]:
        """Return the static role specifications for registration."""
        return MONITORED_AGENT_SPECS
