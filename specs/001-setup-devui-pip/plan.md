# Implementation Plan: Agent Framework DevUI Setup with Azure AI Foundry

**Branch**: `001-setup-devui-pip` | **Date**: 2025-10-07 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-setup-devui-pip/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Establish the foundational DevUI testing infrastructure for the Microsoft Agent Framework Learning Kit. This feature enables learners to create agents and test them interactively through the DevUI web interface without deployment overhead. The implementation uses Azure AI Foundry (gpt-5 model) with AzureCliCredential for authentication, following Constitution Principle VIII (Linear Code Over Abstraction) and Principle IV (Dev UI Testing as Continuous Validation).

## Technical Context

**Language/Version**: Python 3.9-3.11 (per repo prerequisites), C# .NET 9.0+ (for dual-language parity)
**Primary Dependencies**: 
- Python: `agent-framework-devui` (pre-release), `agent-framework`, `azure-identity`, `azure-ai-projects`, `opentelemetry-api`
- C#: `Microsoft.Agents.AI`, `Azure.AI.OpenAI`, `Azure.Identity`, `Microsoft.Extensions.Hosting`
**Storage**: N/A (in-memory state for basic agent testing; thread persistence is out of scope)
**Testing**: 
- Dev UI interactive testing (primary validation method per Constitution Principle IV)
- pytest (Python contract tests - future)
- xUnit (C# contract tests - future)
**Target Platform**: 
- Python: Local development environment (Windows/macOS/Linux) with port 8080 available
- C#: .NET Aspire 9.5 AppHost for observability and orchestration (optional for advanced scenarios)
**Project Type**: Learning kit - single-file agent samples transitioning to DevUI-discoverable directory structure
**Performance Goals**: Agent response time <5 seconds for simple gpt-5 interactions; DevUI launch <10 seconds
**Constraints**: 
- MUST use AzureCliCredential (NO API keys per user requirement)
- MUST follow Constitution Principle VIII (Linear Code Over Abstraction) - single-file, top-to-bottom readable samples
- MUST achieve dual-language parity (C# and Python functional equivalence per Constitution Principle II)
- DevUI port 8080 must be available (or configurable via `--port` flag)
**Scale/Scope**: 
- Single learner, local development
- 1-2 sample agents initially (hello_agent, azure_foundry_agent)
- Documentation for <15 minute setup time (Success Criteria SC-001)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Agent-First Development ✅ PASS
- Each sample starts with a working agent (hello_agent → azure_foundry_agent)
- Agents are validated in DevUI before introducing complexity
- Clear agent purpose defined in spec (User Story 1: basic chat, User Story 2: Azure AI Foundry integration)
- Observable behavior through telemetry (FR-006)

### Principle II: Dual-Language Parity ✅ PASS
- Python implementation is primary (DevUI package is Python-first)
- C# parity required per FR-008 and Technical Context
- Both languages achieve identical capabilities: agent creation, DevUI launch, Azure AI Foundry connection
- Documentation explains language-specific idioms (spec User Story 3)

### Principle III: Workflow Orchestration as Composition ✅ PASS (N/A)
- This feature is agent-only; no workflows introduced
- Workflows are explicitly out of scope per spec "Out of Scope" section

### Principle IV: Dev UI Testing as Continuous Validation ✅ PASS
- DevUI is the primary testing interface (FR-005, FR-009)
- Dev UI testing with telemetry viewing is mandatory (User Story 1, acceptance scenario 4)
- Agents follow DevUI directory structure with `__init__.py` exports (per constitution v1.2.0)
- Programmatic `serve()` pattern for single-file learning samples (Principle VIII alignment)

### Principle V: Observability and Telemetry ✅ PASS
- OpenTelemetry required per FR-006
- LLM/GenAI telemetry for gpt-5 calls (User Story 2, acceptance scenario 3)
- Telemetry visible in DevUI console (User Story 4, all acceptance scenarios)
- AgentRunUpdateEvent lifecycle tracking (User Story 4, acceptance scenario 3)

### Principle VI: Persistence and State Management ✅ PASS (N/A)
- Thread persistence explicitly out of scope per spec "Out of Scope" and Technical Context
- In-memory state sufficient for basic agent testing
- Future features will address thread serialization/deserialization

### Principle VII: Experimentation Over Premature Optimization ✅ PASS
- Samples use hardcoded configs initially (Azure endpoint, model name)
- `.env` externalization follows DevUI auto-loading when transitioning to directory structure
- "Hello World" equivalent exists (hello_agent in User Story 1)
- Progression: single-file → DevUI-discoverable documented in spec User Story 3

### Principle VIII: Linear Code Over Abstraction ✅ PASS
- Single-file samples mandatory per FR-007 and Success Criteria SC-005 (<100 lines)
- Top-to-bottom readable without jumping between files
- NO helper classes, base classes, or abstractions (constitution NON-NEGOTIABLE requirement)
- Raw SDK patterns exposed for learning

**GATE RESULT: ✅ PASS - All applicable principles satisfied. No violations requiring justification.**

---

## Phase 1 Re-Evaluation: Constitution Compliance Post-Design

**Date**: 2025-10-07  
**Artifacts Reviewed**: research.md, data-model.md, quickstart.md

### Principle I: Agent-First Development ✅ PASS (Re-confirmed)
- Quickstart.md demonstrates hello_agent as first working agent
- Data model Entity 1 (Agent) is the primary entity
- All other entities (DevUI Config, Telemetry Event) support agent testing

### Principle II: Dual-Language Parity ✅ PASS (Re-confirmed)
- Quickstart provides Python implementation
- Research.md documents C# equivalent patterns
- Both languages use identical SDK concepts (AzureCliCredential, agent.run())

### Principle IV: Dev UI Testing as Continuous Validation ✅ PASS (Re-confirmed)
- Quickstart Step 4 validates agent in DevUI web interface
- DevUI Configuration entity (data-model.md) follows constitution v1.2.0 directory structure
- Telemetry viewing documented in quickstart Step 5

### Principle V: Observability and Telemetry ✅ PASS (Re-confirmed)
- Data model Entity 3 (Telemetry Event) captures LLM token usage
- Quickstart Step 5 demonstrates telemetry viewing
- Research.md Decision 4 documents OpenTelemetry integration

### Principle VII: Experimentation Over Premature Optimization ✅ PASS (Re-confirmed)
- Quickstart uses hardcoded endpoint/model (Step 3.2, lines 13-16)
- Optional .env externalization documented as "Next Steps"
- Research.md Decision 6 documents config progression path

### Principle VIII: Linear Code Over Abstraction ✅ PASS (Re-confirmed)
- Quickstart sample is 29 lines (within SC-005 <100 line requirement)
- Single-file `__init__.py` with inline comments
- NO helper classes, base classes, or abstractions
- Data model uses raw SDK types (AzureCliCredential, AzureAIAgentClient)

**FINAL GATE RESULT: ✅ PASS - Phase 1 design artifacts comply with all 8 constitution principles. Ready for Phase 2 (tasks generation).**

## Project Structure

### Documentation (this feature)

```
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
# Python Agents (DevUI-discoverable structure)
agents/
├── hello_agent/
│   ├── __init__.py          # Exports: agent = ChatAgent(...)
│   ├── README.md            # Learning objective: basic agent creation
│   └── .env                 # Optional: future externalized config
├── azure_foundry_agent/
│   ├── __init__.py          # Exports: agent with Azure AI Foundry + gpt-5
│   ├── README.md            # Learning objective: Azure AI Foundry integration
│   └── .env                 # Optional: AZURE_ENDPOINT, MODEL_NAME
└── .env                     # Shared: Azure AI Foundry endpoint (optional)

# C# Agents (dual-language parity)
csharp/
└── agents/
    ├── AzureOpenAIChatCompletionAgent/
    │   ├── Program.cs       # Minimal console app, Aspire-hostable
    │   └── README.md        # C#-specific guidance
    └── AzureFoundryAgent/
        ├── Program.cs       # Azure.AI.OpenAI + Azure.Identity
        └── README.md

# Documentation (learning kit)
docs/
├── setup-devui.md           # DevUI installation and first run
├── azure-ai-foundry.md      # Azure AI Foundry configuration guide
└── telemetry-guide.md       # Understanding OpenTelemetry output

# Tests (future - out of scope for initial feature)
tests/
├── python/
│   └── test_agents.py       # pytest contract tests
└── csharp/
    └── AgentTests.cs        # xUnit contract tests
```

**Structure Decision**: 
- **DevUI-discoverable layout** per constitution v1.2.0: each agent in subdirectory with `__init__.py` export
- **Programmatic single-file samples** for initial learning (Principle VIII): `hello_agent/__init__.py` is self-contained <100 lines
- **C# parallel structure** under `/csharp/` for dual-language parity (Principle II)
- **Documentation** in `/docs/` follows Microsoft Learn structure alignment
- **Tests** deferred to future feature (not P1 requirement)

## Complexity Tracking

*Fill ONLY if Constitution Check has violations that must be justified*

**Status**: N/A - No constitution violations detected. All 8 principles satisfied.

---

## Phase Completion Summary

### Phase 0: Research ✅ Complete
**Artifact**: `research.md` (273 lines)  
**Deliverables**:
- 8 technology decisions documented with rationale
- Best practices for DevUI, Azure AI Foundry, OpenTelemetry
- Decisions log with constitutional alignment
- All NEEDS CLARIFICATION items resolved (none existed)

**Key Findings**:
- DevUI default port is 8080 (NOT 3979 as spec states)
- Programmatic `serve()` pattern aligns with Principle VIII
- AzureCliCredential is production-ready pattern
- OpenTelemetry built into Agent Framework SDK

### Phase 1: Design ✅ Complete
**Artifacts**: `data-model.md` (300+ lines), `quickstart.md` (400+ lines)  
**Deliverables**:
- 3 entities defined: Agent, DevUI Configuration, Telemetry Event
- Quickstart guide targeting <10 minute setup (SC-001)
- Code samples <100 lines (SC-005)
- API contracts skipped (N/A for learning samples)

**Key Design Decisions**:
- Minimal entity set (3 entities, no abstraction layers)
- Single-file agent samples (Principle VIII compliance)
- Hardcoded config → .env progression path
- Direct SDK types (no wrapper classes)

### Phase 2: Tasks Generation ⏭️ Next
**Command**: User must run `/speckit.tasks` to generate `tasks.md`  
**Note**: Tasks generation is NOT part of the `/speckit.plan` workflow per prompt instructions  
**Expected Output**: Actionable task list organized by user story (P1/P2/P3)

---

## Implementation Readiness

### ✅ Ready to Implement
- [x] Technical context complete (no unknowns)
- [x] Constitution compliance verified (2 evaluations: pre-design, post-design)
- [x] Research complete (all technology decisions finalized)
- [x] Data model defined (entities, relationships, validation rules)
- [x] Quickstart guide created (step-by-step setup in <10 minutes)
- [x] Success criteria mapped to entities (SC-001 through SC-007)

### ⏭️ Pending (Phase 2)
- [ ] Generate tasks.md via `/speckit.tasks` command
- [ ] Implement hello_agent sample (agents/hello_agent/__init__.py)
- [ ] Implement azure_foundry_agent sample
- [ ] Create documentation files (docs/setup-devui.md, docs/azure-ai-foundry.md, docs/telemetry-guide.md)
- [ ] Implement C# parity samples (csharp/agents/AzureOpenAIChatCompletionAgent/, csharp/agents/AzureFoundryAgent/)
- [ ] Validate in DevUI (interactive testing with telemetry viewing)

---

## Documentation Map

```text
specs/001-setup-devui-pip/
├── spec.md              ✅ Feature requirements (user stories, acceptance criteria)
├── plan.md              ✅ This file (implementation plan)
├── research.md          ✅ Technology decisions and best practices
├── data-model.md        ✅ Entity definitions and relationships
├── quickstart.md        ✅ 10-minute setup guide
├── tasks.md             ⏭️ Next: generate via /speckit.tasks
└── checklists/
    └── requirements.md  📋 Verification checklist (from spec template)
```

---

## Next Command

**User action required**: Run the following command to generate actionable tasks:

```
/speckit.tasks
```

This will create `tasks.md` organized by user story (P1: Basic DevUI Testing, P2: Azure AI Foundry, P3: Telemetry) with specific implementation steps.

**Estimated tasks**: 15-20 tasks across Python implementation, C# parity, documentation, and DevUI validation.
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
