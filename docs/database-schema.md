# AgentDrift — Database Entity Relationship Design

> **Phase 0 Document** | Version 0.1 | 2026-11-27

---

## Entity Relationship Diagram

```
┌─────────────────────────────┐
│           Agent              │
│─────────────────────────────│
│ id: UUID (PK)                │
│ name: VARCHAR                │
│ role: VARCHAR                │
│ framework: VARCHAR           │  ◀── "crewai", "langchain", etc.
│ network: VARCHAR             │  ◀── "monitored" | "monitoring"
│ status: AgentStatus (ENUM)   │
│ created_at: TIMESTAMPTZ      │
│ updated_at: TIMESTAMPTZ      │
└─────────────┬───────────────┘
              │ 1
              │
              │ has many
              │
   ┌──────────▼──────────────────────┐    ┌─────────────────────────────┐
   │      AgentConfiguration          │    │      AgentRoleContract       │
   │──────────────────────────────────│    │─────────────────────────────│
   │ id: UUID (PK)                    │    │ id: UUID (PK)                │
   │ agent_id: UUID (FK → Agent)      │    │ agent_id: UUID (FK → Agent)  │
   │ version: INTEGER                 │    │ version: INTEGER             │
   │ model_id: VARCHAR                │    │ responsibilities: JSONB      │
   │ system_prompt_hash: VARCHAR      │    │ approved_tools: JSONB        │
   │ tool_config: JSONB               │    │ prohibited_actions: JSONB    │
   │ parameters: JSONB                │    │ expected_output_schema: JSONB│
   │ is_active: BOOLEAN               │    │ is_active: BOOLEAN           │
   │ approved_by: VARCHAR             │    │ approved_by: VARCHAR         │
   │ approved_at: TIMESTAMPTZ         │    │ approved_at: TIMESTAMPTZ     │
   │ created_at: TIMESTAMPTZ          │    │ created_at: TIMESTAMPTZ      │
   └──────────────────────────────────┘    └─────────────────────────────┘

   ┌─────────────────────────────────────────────────────────────────┐
   │                      AgentBaseline                               │
   │─────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                    │
   │ agent_id: UUID (FK → Agent)                                      │
   │ version: INTEGER                                                 │
   │ window_start: TIMESTAMPTZ                                        │
   │ window_end: TIMESTAMPTZ                                          │
   │ task_success_rate: FLOAT                                         │
   │ avg_latency_ms: FLOAT                                            │
   │ avg_token_count: FLOAT                                           │
   │ tool_usage_distribution: JSONB  ◀── {tool_name: frequency}      │
   │ failure_rate: FLOAT                                              │
   │ retry_rate: FLOAT                                                │
   │ behavioral_embedding: VECTOR(1536)  ◀── pgvector                │
   │ is_approved: BOOLEAN                                             │
   │ promoted_by: VARCHAR                                             │
   │ promoted_at: TIMESTAMPTZ                                         │
   │ created_at: TIMESTAMPTZ                                          │
   └─────────────────────────────────────────────────────────────────┘

              │ 1
              │ Agent has many executions
              │
   ┌──────────▼──────────────────────────────────────────────────────┐
   │                     AgentExecution                               │
   │─────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                    │
   │ agent_id: UUID (FK → Agent)                                      │
   │ crew_execution_id: UUID  ◀── links to parent crew run           │
   │ correlation_id: UUID     ◀── trace correlation                   │
   │ otel_trace_id: VARCHAR                                           │
   │ otel_span_id: VARCHAR                                            │
   │ status: ExecutionStatus (ENUM)                                   │
   │ started_at: TIMESTAMPTZ                                          │
   │ completed_at: TIMESTAMPTZ                                        │
   │ duration_ms: INTEGER                                             │
   │ prompt_version: INTEGER                                          │
   │ model_id: VARCHAR                                                │
   │ input_token_count: INTEGER                                       │
   │ output_token_count: INTEGER                                      │
   │ error_type: VARCHAR                                              │
   │ error_message: TEXT                                              │
   │ metadata: JSONB                                                  │
   │ created_at: TIMESTAMPTZ                                          │
   └──────────────────────────┬──────────────────────────────────────┘
                              │ 1
                              │ has many
                              │
         ┌────────────────────▼──────────────────────┐
         │                TaskExecution               │
         │───────────────────────────────────────────│
         │ id: UUID (PK)                              │
         │ agent_execution_id: UUID (FK)              │
         │ agent_id: UUID (FK → Agent)                │
         │ task_name: VARCHAR                         │
         │ task_description: TEXT                     │
         │ status: TaskStatus (ENUM)                  │
         │ started_at: TIMESTAMPTZ                    │
         │ completed_at: TIMESTAMPTZ                  │
         │ duration_ms: INTEGER                       │
         │ output_summary: TEXT  ◀── redacted         │
         │ output_embedding: VECTOR(1536)             │
         │ quality_score: FLOAT                       │
         │ token_count: INTEGER                       │
         │ metadata: JSONB                            │
         │ created_at: TIMESTAMPTZ                    │
         └────────────────────┬──────────────────────┘
                              │
                              │ has many
                              │
         ┌────────────────────▼──────────────────────┐
         │               ToolExecution                │
         │───────────────────────────────────────────│
         │ id: UUID (PK)                              │
         │ task_execution_id: UUID (FK)               │
         │ agent_execution_id: UUID (FK)              │
         │ tool_name: VARCHAR                         │
         │ tool_version: VARCHAR                      │
         │ status: ToolStatus (ENUM)                  │
         │ started_at: TIMESTAMPTZ                    │
         │ completed_at: TIMESTAMPTZ                  │
         │ duration_ms: INTEGER                       │
         │ input_hash: VARCHAR  ◀── not raw input     │
         │ result_summary: TEXT                       │
         │ error_message: TEXT                        │
         │ retry_count: INTEGER                       │
         │ metadata: JSONB                            │
         │ created_at: TIMESTAMPTZ                    │
         └───────────────────────────────────────────┘

   ┌─────────────────────────────────────────────────────────────────┐
   │                       TelemetryEvent                             │
   │─────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                    │
   │ agent_id: UUID (FK → Agent)                                      │
   │ agent_execution_id: UUID (FK)                                    │
   │ event_type: VARCHAR  ◀── normalized event name                  │
   │ event_source: VARCHAR  ◀── "crewai" | "otel" | "hook"          │
   │ severity: VARCHAR                                                │
   │ otel_trace_id: VARCHAR                                           │
   │ otel_span_id: VARCHAR                                            │
   │ correlation_id: UUID                                             │
   │ timestamp: TIMESTAMPTZ                                           │
   │ payload: JSONB  ◀── redacted, no secrets                        │
   │ created_at: TIMESTAMPTZ                                          │
   └─────────────────────────────────────────────────────────────────┘

   ┌──────────────────────────────────────────────────────────────────┐
   │                        AgentMessage                               │
   │──────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                     │
   │ sender_agent_id: UUID (FK → Agent)                                │
   │ receiver_agent_id: UUID (FK → Agent)                              │
   │ agent_execution_id: UUID (FK)                                     │
   │ coral_thread_id: VARCHAR  ◀── Coral thread reference             │
   │ message_type: VARCHAR                                             │
   │ content_hash: VARCHAR  ◀── not raw content                       │
   │ content_summary: TEXT                                             │
   │ content_embedding: VECTOR(1536)                                   │
   │ timestamp: TIMESTAMPTZ                                            │
   │ metadata: JSONB                                                   │
   │ created_at: TIMESTAMPTZ                                           │
   └──────────────────────────────────────────────────────────────────┘

   ┌──────────────────────────────────────────────────────────────────┐
   │                       AgentDependency                             │
   │──────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                     │
   │ upstream_agent_id: UUID (FK → Agent)                              │
   │ downstream_agent_id: UUID (FK → Agent)                            │
   │ dependency_type: VARCHAR                                          │
   │ message_count: INTEGER                                            │
   │ first_observed_at: TIMESTAMPTZ                                    │
   │ last_observed_at: TIMESTAMPTZ                                     │
   │ weight: FLOAT  ◀── frequency-based                               │
   │ metadata: JSONB                                                   │
   └──────────────────────────────────────────────────────────────────┘

   ┌──────────────────────────────────────────────────────────────────┐
   │                      BehavioralMetric                             │
   │──────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                     │
   │ agent_id: UUID (FK → Agent)                                       │
   │ window_start: TIMESTAMPTZ                                         │
   │ window_end: TIMESTAMPTZ                                           │
   │ metric_type: VARCHAR                                              │
   │ value: FLOAT                                                      │
   │ sample_count: INTEGER                                             │
   │ ewma_value: FLOAT                                                 │
   │ cusum_pos: FLOAT                                                  │
   │ cusum_neg: FLOAT                                                  │
   │ baseline_deviation: FLOAT                                         │
   │ metadata: JSONB                                                   │
   │ created_at: TIMESTAMPTZ                                           │
   └──────────────────────────────────────────────────────────────────┘

   ┌──────────────────────────────────────────────────────────────────┐
   │                       DriftDetection                              │
   │──────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                     │
   │ agent_id: UUID (FK → Agent)                                       │
   │ baseline_id: UUID (FK → AgentBaseline)                            │
   │ detected_at: TIMESTAMPTZ                                          │
   │ drift_category: DriftCategory (ENUM)                              │
   │ severity: DriftSeverity (ENUM)                                    │
   │ statistical_score: FLOAT                                          │
   │ performance_score: FLOAT                                          │
   │ semantic_score: FLOAT                                             │
   │ coordination_score: FLOAT                                         │
   │ combined_score: FLOAT                                             │
   │ score_weights: JSONB                                              │
   │ supporting_evidence: JSONB                                        │
   │ detection_method: VARCHAR                                         │
   │ status: VARCHAR  ◀── "open" | "confirmed" | "dismissed"          │
   │ created_at: TIMESTAMPTZ                                           │
   └──────────────────────────┬───────────────────────────────────────┘
                              │ many-to-one
                              │
   ┌──────────────────────────▼───────────────────────────────────────┐
   │                        DriftIncident                              │
   │──────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                     │
   │ title: VARCHAR                                                    │
   │ severity: IncidentSeverity (ENUM)                                 │
   │ status: IncidentStatus (ENUM)                                     │
   │ primary_agent_id: UUID (FK → Agent)                               │
   │ affected_agent_ids: UUID[]                                        │
   │ drift_category: DriftCategory (ENUM)                              │
   │ coral_thread_id: VARCHAR  ◀── investigation thread               │
   │ detected_at: TIMESTAMPTZ                                          │
   │ investigation_started_at: TIMESTAMPTZ                             │
   │ resolved_at: TIMESTAMPTZ                                          │
   │ root_cause_hypothesis: TEXT                                       │
   │ confidence: FLOAT  ◀── 0.0–1.0, not certainty                   │
   │ propagation_risk: FLOAT                                           │
   │ metadata: JSONB                                                   │
   │ created_at: TIMESTAMPTZ                                           │
   │ updated_at: TIMESTAMPTZ                                           │
   └──────────────────────────┬───────────────────────────────────────┘
                              │
              ┌───────────────┴──────────────────┐
              │                                   │
   ┌──────────▼─────────────────┐    ┌───────────▼─────────────────────┐
   │      IncidentEvidence       │    │        RecoveryProposal          │
   │────────────────────────────│    │─────────────────────────────────│
   │ id: UUID (PK)              │    │ id: UUID (PK)                    │
   │ incident_id: UUID (FK)     │    │ incident_id: UUID (FK)           │
   │ evidence_type: VARCHAR     │    │ proposed_by: VARCHAR             │
   │ source_agent_id: UUID (FK) │    │ proposed_at: TIMESTAMPTZ         │
   │ description: TEXT          │    │ severity: IncidentSeverity       │
   │ supporting_data: JSONB     │    │ actions: JSONB                   │
   │ confidence: FLOAT          │    │ rationale: TEXT                  │
   │ is_confirmed: BOOLEAN      │    │ expected_impact: TEXT            │
   │ reviewed_by: VARCHAR       │    │ status: ProposalStatus (ENUM)    │
   │ created_at: TIMESTAMPTZ    │    │ reviewed_by: VARCHAR             │
   └────────────────────────────┘    │ reviewed_at: TIMESTAMPTZ         │
                                     │ rejection_reason: TEXT           │
                                     │ created_at: TIMESTAMPTZ          │
                                     └───────────────┬─────────────────┘
                                                     │
                                        ┌────────────▼──────────────────┐
                                        │       RecoveryAction           │
                                        │───────────────────────────────│
                                        │ id: UUID (PK)                  │
                                        │ proposal_id: UUID (FK)         │
                                        │ action_type: VARCHAR           │
                                        │ target_agent_id: UUID (FK)     │
                                        │ parameters: JSONB              │
                                        │ status: ActionStatus (ENUM)    │
                                        │ executed_at: TIMESTAMPTZ       │
                                        │ executed_by: VARCHAR           │
                                        │ result: JSONB                  │
                                        │ error_message: TEXT            │
                                        │ created_at: TIMESTAMPTZ        │
                                        └───────────────────────────────┘

   ┌──────────────────────────────────────────────────────────────────┐
   │                     EvaluationDataset                             │
   │──────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                     │
   │ name: VARCHAR                                                     │
   │ target_agent_role: VARCHAR                                        │
   │ version: INTEGER                                                  │
   │ samples: JSONB                                                    │
   │ created_at: TIMESTAMPTZ                                           │
   └──────────────────────────────────────────────────────────────────┘

   ┌──────────────────────────────────────────────────────────────────┐
   │                        ExperimentRun                              │
   │──────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                     │
   │ name: VARCHAR                                                     │
   │ scenario: ExperimentScenario (ENUM)                               │
   │ drift_type: DriftCategory (ENUM)                                  │
   │ description: TEXT                                                 │
   │ configuration: JSONB                                              │
   │ status: ExperimentStatus (ENUM)                                   │
   │ started_at: TIMESTAMPTZ                                           │
   │ completed_at: TIMESTAMPTZ                                         │
   │ created_at: TIMESTAMPTZ                                           │
   └──────────────────────────┬───────────────────────────────────────┘
                              │
                   ┌──────────▼───────────────────────────────────────┐
                   │                  ExperimentResult                  │
                   │──────────────────────────────────────────────────│
                   │ id: UUID (PK)                                     │
                   │ experiment_id: UUID (FK)                          │
                   │ metric_name: VARCHAR                              │
                   │ metric_value: FLOAT                               │
                   │ baseline_comparison: VARCHAR                      │
                   │ notes: TEXT                                        │
                   │ created_at: TIMESTAMPTZ                           │
                   └──────────────────────────────────────────────────┘

   ┌──────────────────────────────────────────────────────────────────┐
   │                          AuditLog                                 │
   │──────────────────────────────────────────────────────────────────│
   │ id: UUID (PK)                                                     │
   │ actor: VARCHAR  ◀── "user:admin" | "agent:recovery" | "system"  │
   │ action: VARCHAR                                                   │
   │ resource_type: VARCHAR                                            │
   │ resource_id: UUID                                                 │
   │ before_state: JSONB                                               │
   │ after_state: JSONB                                                │
   │ ip_address: VARCHAR                                               │
   │ metadata: JSONB                                                   │
   │ timestamp: TIMESTAMPTZ                                            │
   └──────────────────────────────────────────────────────────────────┘
```

---

## Key Design Decisions

### UUID Primary Keys
All tables use `UUID` PKs generated at the application layer for distributed-safe identity and traceability.

### JSONB for Flexible Metadata
Structured but schema-flexible data (tool configs, evidence payloads, action parameters) uses JSONB.  
Core query fields (agent_id, severity, status, timestamps) use typed columns with indexes.

### pgvector Selective Usage
Vector columns (`behavioral_embedding`, `output_embedding`, `content_embedding`) are added only where semantic similarity queries provide material value. Not used for general storage.

### Versioned Baselines and Configurations
Both `AgentBaseline` and `AgentConfiguration` carry explicit `version` integers and `is_active` flags.  
Rollback means pointing `is_active` back to a previous approved version — never arbitrary prompt injection.

### Redaction by Design
- `ToolExecution.input_hash` — hash only, no raw tool input
- `AgentMessage.content_hash` — hash only, `content_summary` for debugging
- `TelemetryEvent.payload` — configurable redaction rules applied before insert

### No Business Logic in Models
SQLAlchemy models are pure persistence representations.  
All business rules live in service and detection layers.
