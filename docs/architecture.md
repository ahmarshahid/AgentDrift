# AgentDrift — System Architecture

> **Phase 0 Document** | Version 0.1 | 2026-11-27

---

## 1. Project Summary

AgentDrift is a **runtime monitoring, drift detection, and adaptive recovery platform** for distributed multi-agent AI systems.

It is not a chatbot, an agent orchestration framework, or a simple CRUD application.  
Its purpose is to detect, investigate, and mitigate **behavioral degradation** in autonomous AI agent networks.

---

## 2. High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        AgentDrift Platform                                   │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                     Monitored Agent Network                          │    │
│  │   (CrewAI)                                                           │    │
│  │                                                                       │    │
│  │   ┌──────────┐    ┌───────────┐    ┌─────────┐    ┌──────────┐     │    │
│  │   │  Planner │───▶│ Developer │───▶│  Tester │───▶│ Reviewer │     │    │
│  │   └──────────┘    └───────────┘    └─────────┘    └──────────┘     │    │
│  │          │               │               │               │           │    │
│  │          └───────────────┴───────────────┴───────────────┘           │    │
│  │                                   │                                   │    │
│  │                        CrewAI Event Bus                               │    │
│  │                        + Execution Hooks                              │    │
│  └───────────────────────────────────┬───────────────────────────────────┘    │
│                                      │                                        │
│                         ┌────────────▼────────────┐                          │
│                         │   Instrumentation Layer  │                          │
│                         │                          │                          │
│                         │  ┌────────────────────┐  │                          │
│                         │  │  OTel Collector    │  │                          │
│                         │  │  (Traces + Spans)  │  │                          │
│                         │  └────────────────────┘  │                          │
│                         │  ┌────────────────────┐  │                          │
│                         │  │  Event Normalizer  │  │                          │
│                         │  │  (Framework → DB)  │  │                          │
│                         │  └────────────────────┘  │                          │
│                         └────────────┬─────────────┘                          │
│                                      │                                        │
│            ┌─────────────────────────▼──────────────────────────┐            │
│            │                   Data Layer                         │            │
│            │                                                       │            │
│            │  PostgreSQL (pgvector)        Redis                  │            │
│            │  ┌───────────────────┐    ┌──────────────────┐     │            │
│            │  │  Telemetry Store  │    │  Task Queue      │     │            │
│            │  │  Agent Models     │    │  Metric Cache    │     │            │
│            │  │  Drift Records    │    │  Baseline Cache  │     │            │
│            │  │  Incidents        │    │                  │     │            │
│            │  │  Recovery Audit   │    └──────────────────┘     │            │
│            │  └───────────────────┘                              │            │
│            └─────────────────────────┬──────────────────────────┘            │
│                                      │                                        │
│            ┌─────────────────────────▼──────────────────────────┐            │
│            │                Detection Engine                      │            │
│            │                                                       │            │
│            │  Layer 1: Statistical    Layer 3: Semantic           │            │
│            │  ┌────────────────┐      ┌───────────────────┐     │            │
│            │  │ EWMA / CUSUM   │      │ Embedding Compare │     │            │
│            │  │ JS Divergence  │      │ LLM-as-Judge      │     │            │
│            │  │ Changepoint    │      │ Role Adherence    │     │            │
│            │  └────────────────┘      └───────────────────┘     │            │
│            │                                                       │            │
│            │  Layer 2: Performance    Layer 4: Coordination       │            │
│            │  ┌────────────────┐      ┌───────────────────┐     │            │
│            │  │ Task Quality   │      │ Temporal Graph    │     │            │
│            │  │ Eval Datasets  │      │ G(t) = (V, E(t))  │     │            │
│            │  │ Confidence CI  │      │ NetworkX          │     │            │
│            │  └────────────────┘      └───────────────────┘     │            │
│            │                                                       │            │
│            │  Layer 5: Combined Scoring + Thresholds              │            │
│            │  ┌────────────────────────────────────────────┐     │            │
│            │  │  D_agent(t) = wg*Dg + wr*Dr + wt*Dt + ... │     │            │
│            │  │  D_network(t) = α*Mean + β*Coord + γ*Prop  │     │            │
│            │  └────────────────────────────────────────────┘     │            │
│            └─────────────────────────┬──────────────────────────┘            │
│                                      │                                        │
│  ┌───────────────────────────────────▼────────────────────────────────────┐  │
│  │                   Monitoring Agent Network                               │  │
│  │   (CrewAI + Coral Protocol MCP)                                          │  │
│  │                                                                           │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────┐  ┌──────────────────┐   │  │
│  │  │ Baseline │  │ Monitor  │  │ Peer         │  │ Drift Analyst    │   │  │
│  │  │ Agent    │  │ Agent    │  │ Evaluator    │  │ Agent            │   │  │
│  │  └──────────┘  └──────────┘  └──────────────┘  └──────────────────┘   │  │
│  │                                                                           │  │
│  │                      ┌─────────────────┐                                 │  │
│  │                      │  Recovery Agent  │ ◀── Human Approval Gate        │  │
│  │                      └─────────────────┘                                 │  │
│  │                                                                           │  │
│  │              ┌───────────────────────────────┐                           │  │
│  │              │       Coral Protocol           │                           │  │
│  │              │  Sessions → Threads → Messages │                           │  │
│  │              │  coral_create_thread           │                           │  │
│  │              │  coral_send_message            │                           │  │
│  │              │  coral_wait_for_mention        │                           │  │
│  │              └───────────────────────────────┘                           │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                        FastAPI Backend                               │    │
│  │   /api/v1/agents  /api/v1/drift  /api/v1/incidents  /api/v1/recovery│    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                    Next.js Frontend Dashboard                         │    │
│  │   Overview │ Agent Explorer │ Network Graph │ Incidents │ Recovery   │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Component Responsibilities

### 3.1 Monitored Agent Network

Performs real software engineering tasks using **CrewAI**.  
These agents are **subjects of observation** — they have no awareness of being monitored.

| Agent | Core Responsibility |
|---|---|
| Planner | Decompose requirements into structured task plans |
| Developer | Implement tasks and return code artifacts |
| Tester | Execute tests, validate implementation, report bugs |
| Reviewer | Review implementations, approve or reject deliverables |

Each agent has a fixed **role contract** stored in the database that defines its approved responsibilities, tools, and expected behavior ranges.

### 3.2 Instrumentation Layer

Bridges the monitored agent network and the data layer. Two parallel pipelines:

**A. CrewAI Event Bus** — `BaseEventListener` subscribing to all lifecycle events:
- `CrewKickoffStartedEvent`, `CrewKickoffCompletedEvent`, `CrewKickoffFailedEvent`
- `AgentExecutionStartedEvent`, `AgentExecutionCompletedEvent`, `AgentExecutionErrorEvent`
- `TaskStartedEvent`, `TaskCompletedEvent`, `TaskFailedEvent`
- `ToolExecutionStartedEvent`, `ToolUsageFinishedEvent`, `ToolFailureDetectedEvent`

**B. Execution Hooks** — `@on(InterceptionPoint.PRE_MODEL_CALL)`, `@on(InterceptionPoint.POST_MODEL_CALL)` for LLM-level interception and audit.

**C. OpenTelemetry** — Spans aligned with `gen_ai.*` semantic conventions from `open-telemetry/semantic-conventions-genai`. Framework-agnostic; enables future monitoring of non-CrewAI agents.

### 3.3 Detection Engine

The core technical contribution. **Framework-independent** — it consumes normalized telemetry from PostgreSQL, not CrewAI events directly.

Five detection layers run as **Celery background tasks**:

1. **Statistical** — EWMA, CUSUM, Jensen-Shannon Divergence, Change-Point Detection
2. **Performance** — Task quality against fixed evaluation datasets with confidence intervals
3. **Semantic** — Embedding similarity, LLM-as-judge (treated as noisy signal)
4. **Coordination** — Directed temporal graph `G(t) = (V, E(t))` via NetworkX
5. **Combined Scoring** — Weighted, configurable composite agent-level and network-level scores

### 3.4 Monitoring Agent Network

A **separate CrewAI + Coral network** that operates on drift signals, not raw telemetry.

| Agent | Core Responsibility |
|---|---|
| Baseline Agent | Maintain versioned approved behavioral profiles; require explicit approval before promoting new baselines |
| Monitor Agent | Consume drift scores; generate structured alerts |
| Peer Evaluator | Independent verification of suspicious outputs; never asks the monitored agent to self-report |
| Drift Analyst | Causal investigation; evidence-backed incident reports; distinguishes correlation from causation |
| Recovery Agent | Propose recovery actions; coordinate human approval; audit all actions |

**Coral Protocol** provides the communication substrate: incident-scoped threads, structured messages, and async suspension (`coral_wait_for_mention`).

### 3.5 Data Layer

| Store | Purpose |
|---|---|
| PostgreSQL + pgvector | All persistent state: telemetry, baselines, drift records, incidents, recovery, audit |
| Redis | Celery task queue, metric caches, baseline caches, rate limiting |

pgvector used selectively — only for semantic embedding comparisons where materially beneficial.

### 3.6 FastAPI Backend

Thin API layer. Routes validate input, call services, return response schemas. No business logic in routers.

### 3.7 Frontend Dashboard

Next.js monitoring dashboard. Seven pages: Overview, Agent Explorer, Agent Detail, Network Graph, Incident Management, Recovery Center, Experiments.

---

## 4. Data Flow — Normal Execution

```
1. User triggers a task via API or experiment runner
2. CrewAI Monitored Crew starts execution
3. CrewAI Event Bus fires events → AgentDrift EventListener captures them
4. OTel spans are created in parallel
5. Events are normalized and persisted to PostgreSQL (TelemetryEvent, AgentExecution, TaskExecution, ToolExecution)
6. Celery tasks are queued for metric aggregation
7. BehavioralMetric records are updated
8. Detection Engine layers run as scheduled Celery tasks
9. If drift is detected → DriftDetection record created
10. If severity ≥ threshold → DriftIncident created → Coral thread opened
11. Monitor Agent alerts Peer Evaluator via coral_send_message
12. Peer Evaluator independently evaluates the suspicious agent
13. Drift Analyst produces IncidentEvidence and incident report
14. Recovery Agent proposes RecoveryProposal
15. Human reviews and approves/rejects via API → Frontend
16. If approved → Recovery action executed → Audit logged → Re-evaluation scheduled
```

---

## 5. Coral Protocol Integration Boundaries

Coral is used **only for meaningful agent collaboration**, not telemetry storage.

| Coral IS used for | Coral is NOT used for |
|---|---|
| Opening incident investigation threads | Storing raw telemetry events |
| Alerting monitoring agents of drift | Metric aggregation |
| Peer evaluation request/response | Database writes |
| Drift Analyst sharing findings | Health check pings |
| Recovery proposal coordination | Routine agent outputs |

If Coral is unavailable:
- Monitored agents continue operating
- Statistical detection continues via Celery
- Incident records are created in PostgreSQL
- Monitoring agents enter **DEGRADED_COMMUNICATION** state
- Recovery proposals still require human approval via API

---

## 6. Security Architecture

- All agent-generated outputs are treated as **untrusted input**
- Recovery Agent cannot unilaterally modify agent prompts, credentials, or tools
- All consequential changes require deterministic **human approval** via `/api/v1/recovery/{id}/approve`
- Role-based access control on all sensitive operational endpoints
- Prompt and configuration **versioning** — rollback is to a stored approved version, not arbitrary input
- Sensitive data **redaction** in telemetry (API keys, full prompts, PII)
- Configurable **retention policies** per telemetry type
- Complete **AuditLog** for every system action

---

## 7. Technology Stack Summary

| Layer | Technology | Version Notes |
|---|---|---|
| Python | 3.12 | Fully supported by CrewAI (>=3.10, <3.14) |
| Backend framework | FastAPI | Latest stable |
| ORM | SQLAlchemy 2 | Async-compatible |
| Migrations | Alembic | — |
| Database | PostgreSQL 16 | With pgvector extension |
| Cache / Queue | Redis 7 | — |
| Background tasks | Celery | — |
| Agent framework | CrewAI | Latest; uses `BaseEventListener`, `@on` hooks |
| Agent communication | Coral Protocol | Via MCP tools: `coral_create_thread`, `coral_send_message`, `coral_wait_for_mention` |
| Tracing | OpenTelemetry Python | `gen_ai.*` semantic conventions |
| Scientific computing | NumPy, SciPy, Pandas, scikit-learn | — |
| Graph analysis | NetworkX | For coordination graph |
| HTTP client | HTTPX | Async |
| Env management | uv | Recommended by CrewAI |
| Frontend | Next.js 15 + React 19 + TypeScript | — |
| UI components | shadcn/ui + Tailwind CSS | — |
| Charts | Recharts | — |
| Data fetching | TanStack Query | — |
| Containerization | Docker + Docker Compose | — |
| CI | GitHub Actions | — |

---

## 8. Architectural Decisions

### ADR-0001: Feature-oriented backend structure
Chosen over flat structure to support independent domain evolution (agents, drift, incidents, recovery, experiments) without cross-contamination.

### ADR-0002: Framework-independent detection engine
The detection engine reads normalized telemetry from PostgreSQL, not CrewAI event objects. This ensures the engine works with any future agent framework.

### ADR-0003: Coral for coordination, not telemetry
Separating telemetry (PostgreSQL) from agent communication (Coral) keeps the monitoring system operational if Coral is unavailable.

### ADR-0004: Human-in-the-loop for consequential recovery
No automated modification of agent prompts, tools, or credentials. All consequential actions require explicit human approval and are audited.

### ADR-0005: LLM-as-judge is a noisy signal
Semantic evaluation scores are weighted components of the combined drift score, not authoritative verdicts. Statistical evidence must corroborate semantic signals.

### ADR-0006: uv for dependency management
Recommended by CrewAI documentation. Faster resolution, deterministic lockfiles, Python version pinning.
