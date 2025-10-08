# Data Model: Agent Framework DevUI Setup

**Feature**: 001-setup-devui-pip  
**Date**: 2025-10-07  
**Phase**: Phase 1 - Entity Design

## Overview

This document defines the key entities and their relationships for DevUI testing infrastructure. The data model is intentionally minimal, reflecting the learning kit's focus on SDK patterns over complex abstractions (Constitution Principle VIII).

---

## Entity 1: Agent

**Description**: Represents a conversational AI component configured with Azure AI Foundry endpoint, model name, and credential provider. The fundamental unit of the Microsoft Agent Framework.

### Properties

| Property | Type | Required | Default | Validation | Description |
|----------|------|----------|---------|------------|-------------|
| `name` | `string` | Yes | - | Non-empty | Human-readable agent identifier (e.g., "AzureOpenAIChatCompletionAgent", "AzureFoundryAgent") |
| `instructions` | `string` | Yes | - | Non-empty | System prompt defining agent's role and behavior |
| `project_endpoint` | `string` | Yes | - | HTTPS URL | Azure AI Foundry project endpoint (format: `https://<project>.services.ai.azure.com/api/projects/<project-id>`) |
| `model_deployment_name` | `string` | Yes | - | Non-empty | Model identifier in Azure AI Foundry (e.g., "gpt-5", "gpt-4o-mini") |
| `credential` | `AzureCliCredential` | Yes | - | Valid Azure CLI session | Authentication provider from `azure.identity.aio` |

### State Transitions

```
[Created] → [Running] → [Completed/Error]
```

- **Created**: Agent instantiated via `AzureAIAgentClient().create_agent()`
- **Running**: Agent processing a user message via `agent.run(message)`
- **Completed**: Agent returns response with text and telemetry
- **Error**: Authentication failure, network timeout, or model error

### Validation Rules

- `project_endpoint` MUST be accessible via network (30-second timeout)
- `credential` MUST have valid Azure CLI token (check with `az account show`)
- `model_deployment_name` MUST exist in the specified Azure AI Foundry project
- `instructions` MUST be <10,000 characters (Azure AI Foundry limit)

### Relationships

- **Has One** DevUI Configuration (for testing)
- **Emits Many** Telemetry Events (during execution)

### Example (Python)

```python
from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential

async with AzureCliCredential() as credential:
    agent = AzureAIAgentClient(
        project_endpoint="https://agents-foundry.services.ai.azure.com/api/projects/agents-project",
        model_deployment_name="gpt-5",
        async_credential=credential
    ).create_agent(
        instructions="You are a helpful assistant that explains concepts clearly.",
        name="AzureOpenAIChatCompletionAgent"
    )
```

---

## Entity 2: DevUI Configuration

**Description**: Settings for launching the DevUI testing interface. Controls port, agent discovery, and telemetry viewing.

### Properties

| Property | Type | Required | Default | Validation | Description |
|----------|------|----------|---------|------------|-------------|
| `entities` | `List[Agent]` | Yes | - | Non-empty list | Agents to expose in DevUI |
| `port` | `int` | No | `8080` | 1024-65535 | HTTP port for DevUI web interface |
| `auto_open` | `bool` | No | `False` | - | Automatically open browser to `http://localhost:{port}` |
| `tracing` | `str` | No | `None` | "framework", "workflow", "all" | Enable console telemetry output |

### State Transitions

```
[Configured] → [Launching] → [Running] → [Stopped]
```

- **Configured**: DevUI parameters set via `serve()` or CLI flags
- **Launching**: HTTP server starting, port binding
- **Running**: DevUI web interface accessible at `http://localhost:{port}`
- **Stopped**: User terminates process (Ctrl+C) or calls shutdown

### Validation Rules

- `port` MUST be available (not already bound by another process)
- `entities` MUST contain at least one valid Agent instance
- If `tracing` set, console output MUST show telemetry events

### Relationships

- **References Many** Agents (testing subjects)
- **Produces Many** Telemetry Events (via tracing flag)

### Example (Programmatic)

```python
from agent_framework.devui import serve

serve(
    entities=[agent],
    port=8080,
    auto_open=True
)
```

### Example (CLI)

```bash
devui ./agents --port 8080 --tracing framework
```

---

## Entity 3: Telemetry Event

**Description**: Observable data emitted during agent execution. Captured by OpenTelemetry and displayed in DevUI console or logs.

### Properties

| Property | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `event_type` | `string` | Yes | - | Event category (e.g., "invoke_agent", "chat", "gen_ai.client.operation.duration") |
| `timestamp` | `datetime` | Yes | Auto-generated | ISO 8601 timestamp of event occurrence |
| `agent_name` | `string` | Yes | - | Name of the agent that emitted the event |
| `model_name` | `string` | Conditional | - | LLM model name (e.g., "gpt-5") for chat events |
| `prompt_tokens` | `int` | Conditional | - | Token count for user input (LLM events only) |
| `completion_tokens` | `int` | Conditional | - | Token count for model response (LLM events only) |
| `total_tokens` | `int` | Conditional | - | Sum of prompt + completion tokens (LLM events only) |
| `duration_ms` | `float` | Yes | - | Event execution time in milliseconds |
| `status` | `string` | Yes | - | Event outcome: "success", "error", "timeout" |
| `error_message` | `string` | Conditional | - | Error details if status is "error" |

### Event Types

#### 1. Agent Invocation Event
- **Type**: `invoke_agent`
- **Fields**: `agent_name`, `duration_ms`, `status`
- **Trigger**: User sends message to agent via DevUI

#### 2. LLM Chat Event
- **Type**: `chat`
- **Fields**: `agent_name`, `model_name`, `prompt_tokens`, `completion_tokens`, `total_tokens`, `duration_ms`, `status`
- **Trigger**: Agent calls Azure AI Foundry model

#### 3. Operation Duration Event
- **Type**: `gen_ai.client.operation.duration`
- **Fields**: `agent_name`, `duration_ms`, `status`
- **Trigger**: Any agent operation completes

### State Transitions

```
[Emitted] → [Captured] → [Displayed/Logged]
```

- **Emitted**: Agent or SDK generates telemetry data
- **Captured**: OpenTelemetry collector receives event
- **Displayed**: DevUI console shows event (if `--tracing` enabled)
- **Logged**: Event persisted to file or observability backend (optional)

### Validation Rules

- `event_type` MUST match OpenTelemetry semantic conventions
- LLM events MUST include token counts when model interaction occurs
- `duration_ms` MUST be non-negative
- `timestamp` MUST be in UTC

### Relationships

- **Emitted By** One Agent
- **Viewed In** One DevUI Configuration

### Example (Console Output)

```json
{
  "event_type": "chat",
  "timestamp": "2025-10-07T14:32:15.123Z",
  "agent_name": "AzureOpenAIChatCompletionAgent",
  "model_name": "gpt-5",
  "prompt_tokens": 15,
  "completion_tokens": 42,
  "total_tokens": 57,
  "duration_ms": 1234.5,
  "status": "success"
}
```

---

## Entity Relationship Diagram

```
┌─────────────────────────┐
│       Agent             │
│ - name                  │
│ - instructions          │
│ - project_endpoint      │
│ - model_deployment_name │
│ - credential            │
└───────────┬─────────────┘
            │
            │ has one
            ▼
┌─────────────────────────┐
│   DevUI Configuration   │
│ - entities (list)       │
│ - port                  │
│ - auto_open             │
│ - tracing               │
└───────────┬─────────────┘
            │
            │ views/tests
            ▼
┌─────────────────────────┐
│    Telemetry Event      │
│ - event_type            │
│ - timestamp             │
│ - agent_name            │
│ - model_name            │
│ - prompt_tokens         │
│ - completion_tokens     │
│ - total_tokens          │
│ - duration_ms           │
│ - status                │
└─────────────────────────┘
```

---

## Design Decisions

### 1. Minimal Entity Set
**Decision**: Only three entities (Agent, DevUI Configuration, Telemetry Event)  
**Rationale**: Constitution Principle VIII (Linear Code Over Abstraction) prohibits unnecessary abstractions. Learning samples don't need entity hierarchies or data access layers.

### 2. No Persistence Layer
**Decision**: All entities are in-memory; no database or file storage  
**Rationale**: Thread persistence is out of scope per spec. Basic agent testing requires only transient state.

### 3. Embedded Validation
**Decision**: Validation rules documented in entity properties, not separate validator classes  
**Rationale**: Principle VIII compliance - validation logic is inline in SDK calls (e.g., Azure SDK raises exceptions for invalid credentials).

### 4. Direct SDK Types
**Decision**: Use SDK types directly (`AzureCliCredential`, `AzureAIAgentClient`) instead of wrapper classes  
**Rationale**: NON-NEGOTIABLE Principle VIII requirement - expose raw SDK patterns for learning.

---

## Integration Points

### Agent → Azure AI Foundry
- **Protocol**: HTTPS POST to `/agents/{id}/run`
- **Authentication**: Bearer token from `AzureCliCredential.get_token()`
- **Payload**: JSON with `messages`, `instructions`, `model`
- **Response**: JSON with `text`, `metadata`, `telemetry`

### DevUI → Agent
- **Protocol**: In-process Python function call (`agent.run()`)
- **Input**: User message string from web UI
- **Output**: Agent response object (text + metadata)

### OpenTelemetry → DevUI Console
- **Protocol**: OTLP (OpenTelemetry Protocol) via SDK exporters
- **Transport**: Console output (stdout) or OTLP/HTTP endpoint
- **Format**: JSON structured logs

---

## Success Criteria Mapping

| Success Criteria | Entity Involvement | Validation Method |
|------------------|-------------------|-------------------|
| SC-001: <10 minute setup | Agent, DevUI Configuration | Time learner from pip install to first response |
| SC-002: AzureCliCredential auth | Agent (`credential` property) | No API keys in code; `az login` required |
| SC-003: <5 second response | Agent, Telemetry Event | Measure `duration_ms` in LLM chat events |
| SC-004: 100% telemetry | Telemetry Event | Every `agent.run()` emits at least one event |
| SC-005: <100 line samples | Agent, DevUI Configuration | Count lines in `__init__.py` files |
| SC-006: DevUI testing | DevUI Configuration | Agent testable via web UI without deployment |
| SC-007: Dual-language parity | Agent (Python + C#) | Identical capabilities in both languages |

---

## Next Steps

**Phase 1 Remaining Tasks**:
1. ~~Generate data-model.md~~ ✅ Complete
2. Generate contracts/ (N/A - no API contracts for learning samples)
3. Generate quickstart.md (10-minute setup guide)

**Phase 2**: Generate tasks.md via `/speckit.tasks` command
