<!--
Sync Impact Report - Version 2.0.1 → 2.0.2
==================================================
Version Change: 2.0.1 → 2.0.2
Change Type: PATCH (Directory structure clarification; no semantic changes)

Modified Sections:
- **Repository Structure**: Replaced `agents/` and `workflows/` references with `samples/python/` and `samples/csharp/`
- **Principle I**: Updated to reference concept-based sample directories
- **Development Workflow**: Updated paths to reflect samples/ structure

Key Changes:
- Directory structure now uses `samples/python/<concept_name>/` and `samples/csharp/<ConceptName>/`
- Each subdirectory teaches ONE specific concept (e.g., Azure AI Content Understanding)
- Naming conventions: snake_case (Python), PascalCase (C#)
- Each concept directory is self-contained with README.md stating learning objective
- Maintains all 8 constitutional principles; structure change only

Rationale:
Clarified that the learning kit uses concept-based organization rather than generic "agents" and "workflows"
folders. Each concept directory demonstrates one specific SDK feature or pattern, aligning with Principle I
(Agent-First Development) and Principle II (Dual-Language Parity). This is a structural clarification that
does not change any constitutional principles.

Previous Version History:
- Version 2.0.0 → 2.0.1: Added language-specific testing guidance and SDK abstraction clarifications
-->

# Microsoft Agent Framework Learning Kit Constitution

## Core Principles

### Principle I: Agent-First Development

Every sample starts with a working agent before adding complexity. This principle ensures:

- Agents are the primary unit of composition
- Each sample demonstrates ONE clear concept (e.g., Azure AI Content Understanding, function calling, memory)
- Sample structure: `samples/python/<concept_name>/` and `samples/csharp/<ConceptName>/`
- Each concept directory is self-contained with all files needed to demonstrate that ONE feature
- Additional features (tools, workflows, persistence) are layered incrementally
- Developers can run and understand samples within minutes of cloning

**Rationale**: Learning compounds when foundational patterns work first. Complex multi-agent
systems become tractable when developers master single-agent mechanics through working examples.
Concept-based organization ensures each directory teaches exactly one SDK pattern.

### Principle II: Dual-Language Parity

C# and Python MUST achieve functional parity across all concept samples. This principle requires:

- Identical capabilities demonstrated in both `samples/python/` and `samples/csharp/` folders
- Matching folder structure (e.g., `samples/python/azure_ai_content_understanding/` mirrors `samples/csharp/AzureAIContentUnderstanding/`)
- Naming conventions: snake_case for Python directories, PascalCase for C# directories
- Equivalent authentication patterns (AzureCliCredential in both SDKs)
- Parallel observability (OpenTelemetry enabled identically)
- Each concept implemented in both languages with identical learning objectives

**Rationale**: Microsoft Agent Framework targets both ecosystems equally. Developers switching
languages or working in hybrid teams must find familiar patterns regardless of language choice.
Concept-based parity ensures learners can switch languages while maintaining conceptual continuity.

### Principle III: Workflow Orchestration as Composition

Workflows are explicit agent compositions demonstrating orchestration patterns:

- Sequential: Agent A → Agent B → Agent C (pipeline pattern)
- Fan-out: Agent A → [Agent B, Agent C, Agent D] → Aggregate (parallel execution)
- Conditional: Agent A → decision → Agent B OR Agent C (dynamic routing)
- Each workflow sample shows raw orchestration code (not hidden behind abstractions)

**Rationale**: Understanding agent coordination requires seeing the orchestration logic explicitly.
Production frameworks can abstract later; learning requires visible control flow.

### Principle IV: Dev UI Testing as Continuous Validation

All agents MUST be testable locally before any production deployment. Testing tools are **language-specific**:

**Python**:

- Primary tool: `agent-framework-devui` (pip package)
- Programmatic API: `from agent_framework.devui import serve`
- CLI discovery: `devui ./agents --port 8080 --tracing framework`
- Two-file pattern enforced: `agent.py` (implementation) + `__init__.py` (export)
- Module-level agent variable required (NOT function-wrapped)

**C#**:

- Current tool: Bot Framework Emulator (temporary solution per Microsoft)
- Microsoft documentation states: "will be updated with improved tool soon"
- Future: Expect Python DevUI parity when C# tool released

**Optional (Both Languages)**:

- Microsoft 365 Agents Playground: Teams/Copilot integration testing
- Installation: npm/winget available

**DevUI Testing Validates**:

- Authentication (Azure CLI credentials)
- Tool execution (function calling)
- Telemetry (OpenTelemetry events)
- Multi-turn conversations (thread/run lifecycle)

**Rationale**: DevUI enables zero-deployment validation. Developers confirm agent behavior locally
before introducing cloud complexity, accelerating the learning feedback loop. Language-specific
tools reflect Microsoft's preview-stage Agent Framework SDK maturity.

### Principle V: Observability and Telemetry

OpenTelemetry enabled from the first agent; LLM/GenAI events captured by default:

- All agents call `.UseOpenTelemetry()` (C#) or equivalent Python SDK method
- Console output includes: model name, token counts (prompt/completion/total), request duration
- Structured logging with timestamps and event types
- Telemetry visible in DevUI console and compatible with Application Insights
- No observability added "later"—instrumentation is foundational

**Rationale**: Observability teaches operational awareness. Developers see cost/latency/token
implications immediately, building production intuition during learning.

### Principle VI: Persistence and State Management

Threads, memory, and multi-turn conversations demonstrated for all agent types:

- Each agent sample includes a multi-turn conversation example
- Thread/run lifecycle explicitly shown (create thread → add messages → run → poll → extract)
- Memory patterns demonstrated: in-memory, Azure AI Search, custom implementations
- State management visible in code (not hidden in frameworks)

**Rationale**: Production agents require conversational state. Samples must show thread mechanics
to prepare developers for real-world stateful interactions.

### Principle VII: Experimentation Over Premature Optimization

Clarity prioritized over production patterns; hardcoded configuration acceptable initially:

- Inline API endpoints and model names in early samples (with `.env.template` for user values)
- Single-file implementations preferred (exceptions justified per Principle VIII)
- Comments explain SDK patterns, not abstraction layers
- Optimization deferred until pattern mastered (e.g., connection pooling, retry logic, caching)

**Rationale**: Premature abstraction obscures learning. Hardcoded values in samples accelerate
comprehension; production refactoring is a separate teaching moment.

### Principle VIII: Linear Code Over Abstraction (NON-NEGOTIABLE)

Single-file, top-to-bottom readable samples; NO **custom** helper classes, builders, or
AI-generated abstractions:

- Sample implementation in ONE file showing raw SDK calls (e.g., `main.py`, `Program.cs`)
- NO custom base classes, managers, coordinators, or "helper" modules
- SDK methods called directly (e.g., `agent_client.create_agent(...)`)
- Repeated code across concept samples is ACCEPTABLE (each sample stands alone)
- Code comments explain SDK concepts, not abstraction rationale
- Each concept directory in `samples/python/` or `samples/csharp/` demonstrates ONE pattern linearly

**CRITICAL CLARIFICATION**: This prohibition applies to **CUSTOM abstractions in sample code**.
Using **framework-provided SDK classes** (e.g., `ChatClientAgent`, `WorkflowBuilder`, `ChatOptions`,
`AzureCliCredential`) is **required and encouraged**. The goal is to show raw SDK usage, NOT to
wrap the SDK in additional abstraction layers.

**Examples**:

- ✅ GOOD: `agent = AzureAIAgentClient(...).create_agent(...)`  
- ✅ GOOD: `workflow = WorkflowBuilder().add_edge(...).build()`  
- ❌ BAD: `agent = AgentFactory.create(type='chat', config={...})`  
- ❌ BAD: `class BaseAgent: ...` (custom base class for samples)

**Enforcement**: PRs introducing **custom** abstraction layers (classes inheriting from custom base
classes, factory patterns, builders) will be REJECTED regardless of engineering merit.

**Rationale**: Custom abstraction aids production maintainability but hinders learning. Developers
must see SDK mechanics explicitly to build mental models. Framework-provided abstractions are the
learning target; custom wrappers hide the SDK. Once patterns are mastered through linear samples,
developers can apply software engineering principles independently in production code.

## Development Workflow

### Spec Kit Flow (Required for All Features)

1. **Specification**: Run `.specify/scripts/powershell/create-new-feature.ps1 "description"`
   - Generates `specs/###-feature-name/spec.md` with prioritized user stories (P1/P2/P3)
   - Each story MUST be independently testable (delivers standalone value)

2. **Planning**: Populate `specs/###-feature-name/plan.md`
   - **GATE**: Constitution Check MUST pass (all 8 principles validated)
   - Document technical context, dependencies, assumptions
   - Justify any complexity that appears to violate principles

3. **Research**: Document technology decisions in `specs/###-feature-name/research.md`
   - Explain WHY choices were made (rationale over implementation)
   - Compare alternatives considered
   - Link to official SDK documentation

4. **Tasks**: Generate `specs/###-feature-name/tasks.md`
   - Organized by user story (enables incremental delivery)
   - Each task references specific file paths
   - Test tasks marked OPTIONAL (only if spec requires)

5. **Implementation**: Execute tasks while enforcing Principle VIII
   - Single-file samples
   - Test in DevUI after each agent completion
   - Emit OpenTelemetry events

6. **Validation**: Review `specs/###-feature-name/checklists/requirements.md`
   - All acceptance criteria from spec.md met
   - Constitution compliance verified (especially Principle VIII)
   - DevUI testing completed with screenshots/logs

### Configuration Security (CRITICAL)

**NEVER use fallback values for environment variables in code**:

```python
# ❌ WRONG - Violates security
endpoint = os.getenv("AZURE_ENDPOINT", "https://default.com")

# ✅ CORRECT - Fail explicitly with actionable guidance
endpoint = os.getenv("AZURE_ENDPOINT")
if not endpoint:
    raise ValueError(
        "❌ AZURE_ENDPOINT not set.\n"
        "💡 Copy .env.template to .env and configure."
    )
```

**Rationale**: Fallback values risk committing sensitive configuration (endpoints, model names)
to public repositories. Explicit validation with clear error messages guides developers to
`.env.template` files.

## Quality Standards

### Pull Request Requirements

- [ ] Constitution compliance verified (all 8 principles)
- [ ] Dual-language parity (C# + Python functional equivalence)
- [ ] DevUI testing completed (screenshots/logs in PR description)
- [ ] OpenTelemetry enabled (telemetry events visible in console)
- [ ] Single-file samples (NO helper classes/abstractions)
- [ ] `.env.template` provided (no fallback values in code)
- [ ] Checklist completed in `specs/###-feature-name/checklists/requirements.md`

### Code Quality Gates

**Python**:

- `black agents/ workflows/ --check` (formatting)
- `pylint agents/ workflows/` (linting)
- `pytest tests/ -v` (tests pass if applicable)

**C#**:

- `dotnet format --verify-no-changes` (formatting)
- `dotnet build /warnaserror` (build with warnings as errors)
- `dotnet test` (tests pass if applicable)

**DevUI**:

- Launch `devui ./agents --port 8080`
- Verify: agent responds, telemetry visible, no auth errors, response time <5s

## Governance

### Amendment Process

1. Propose changes via PR targeting `.specify/memory/constitution.md`
2. Discuss rationale in PR comments (why principle needs modification)
3. Update dependent templates (plan-template.md, spec-template.md, tasks-template.md)
4. Update prompt files (.github/prompts/speckit.*.prompt.md)
5. Require majority approval from maintainers
6. Version bump per semantic versioning:
   - **MAJOR**: Principle removed, redefined, or made less strict
   - **MINOR**: New principle added or existing principle expanded
   - **PATCH**: Clarifications, wording fixes, non-semantic changes

### Compliance Review

- All PRs MUST reference constitution principles addressed
- Principle VIII (Linear Code) violations result in immediate PR rejection
- Constitution supersedes all other development practices
- If principles conflict with SDK updates, constitution takes precedence until amended

### Version Tracking

Track all amendments in Sync Impact Report (HTML comment at file top) with:

- Version change (old → new)
- Modified/added/removed principles
- Affected templates and prompt files
- Rationale for changes

**Version**: 2.0.2 | **Ratified**: 2025-10-21 | **Last Amended**: 2025-10-22
