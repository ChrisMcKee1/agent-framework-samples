<!--
SYNC IMPACT REPORT
==================
Version: 1.2.0 → 1.2.1
Modified: Clarified DevUI two-file pattern based on successful hello_agent implementation

Modified Sections:
- DevUI-Compatible Agent/Workflow Structure: Updated with explicit two-file pattern (agent.py + __init__.py)
- Added code examples for both files showing exact implementation
- Emphasized module-level agent creation requirement
- Clarified async credentials usage (azure.identity.aio.AzureCliCredential)
- Updated Key Requirements to reflect two-file pattern as REQUIRED

Rationale:
- Successful implementation of hello_agent revealed correct DevUI discovery pattern
- Two-file structure (agent.py + __init__.py) follows Python best practices
- Module-level agent creation is required for DevUI CLI discovery
- Async credentials (azure.identity.aio) are mandatory for AzureAIAgentClient
- Previous single-file pattern in __init__.py was incorrect and caused discovery issues

Lessons Learned:
- DevUI discovery requires module-level exports, not function-level
- agent.py contains implementation logic
- __init__.py imports and exports for clean module interface
- This pattern enables both programmatic serve() and CLI discovery

Templates Requiring Updates:
✅ constitution.md - Updated with two-file pattern
✅ copilot-instructions.md - Updated with matching patterns
⚠ .specify/templates/agent-file-template.md - Should be split into two templates
⚠ specs/001-setup-devui-pip/tasks.md - Update T007 validation to reflect two-file pattern

Previous Version Info:
Version: 1.1.0 → 1.2.0 (Added DevUI directory structure requirements)
Version: 1.0.0 → 1.1.0 (Added Principle VIII - Linear Code Over Abstraction)
Version: 0.0.0 → 1.0.0 (Initial constitution creation)
-->

# Microsoft Agent Framework Learning Kit Constitution

## Core Principles

### I. Agent-First Development

**All learning starts with agents.** Every sample, exercise, or test MUST demonstrate a complete agent pattern before introducing complexity. Agents are the fundamental unit of this framework.

**Requirements:**

- Each sample includes a working agent with clear instructions and purpose
- Agents are created, run, and validated before being composed into workflows
- Agent types (ChatClient, Azure AI Foundry, OpenAI Assistants, Responses) are explored systematically
- All agents must have observable behavior (inputs, outputs, telemetry)

**Rationale:** The Microsoft Agent Framework is built on agents as first-class citizens. Understanding individual agents before orchestrating them is essential for mastery.

### II. Dual-Language Parity

**C# and Python implementations MUST achieve functional parity.** Both languages receive equal treatment in learning materials, samples, and test coverage.

**Requirements:**

- Every agent pattern has both C# and Python implementations
- Folder structure mirrors across language boundaries (/csharp/ and /python/)
- Identical capabilities are demonstrated (tools, memory, threads, persistence)
- Documentation explains language-specific idioms when they differ

**Rationale:** The Agent Framework officially supports both C# and Python. This project aims to master both SDKs and understand their respective strengths.

### III. Workflow Orchestration as Composition

**Workflows are compositions of agents and executors.** They MUST NOT obscure the underlying agent behavior. Complexity is introduced incrementally: single agent → sequential → fan-out/fan-in → conditional routing.

**Requirements:**

- Workflows start from documented agent examples
- Each workflow pattern (sequential, concurrent, magentic) has dedicated samples
- Edges and executors are explicitly defined and testable
- Workflow visualization is generated for all complex workflows (Mermaid, SVG)

**Rationale:** Workflows empower orchestration of multiple agents. Learning them as explicit compositions (not magic) ensures developers understand control flow and debugging.

### IV. Dev UI Testing as Continuous Validation

**Dev UI is the primary testing interface.** All agents MUST be testable through the Dev UI before deployment to production channels.

**Requirements:**

- Dev UI (`agent-framework-devui`) is installed and operational for Python projects (`pip install agent-framework-devui --pre`)
- Agents are validated interactively in Dev UI during development via programmatic `serve()` or CLI `devui ./agents`
- Dev UI test sessions are documented (screenshots, conversation logs, telemetry traces)
- Telemetry viewing MUST be enabled during testing (`--tracing framework|workflow|all` for CLI or console output for programmatic)
- No agent is considered "complete" until tested in Dev UI with visible telemetry
- Agent/workflow directories follow DevUI discovery pattern (`__init__.py` exports, `.env` support)

**Rationale:** The Agent Framework provides Dev UI specifically for rapid testing without deployment overhead. DevUI includes built-in telemetry viewing, OpenAI-compatible API, and sample gallery to accelerate learning. Leveraging it ensures agents work as expected before Teams/Copilot integration.

### V. Observability and Telemetry

**All agents and workflows emit telemetry.** Tracing, logging, and metrics are built-in from the start, not bolted on later.

**Requirements:**

- OpenTelemetry is enabled for all agents (via .UseOpenTelemetry() or equivalent)
- LLM/GenAI telemetry events are captured when agents invoke models
- Workflow executions emit event streams (AgentRunUpdateEvent, ExecutorEvent)
- Telemetry is viewable in console, logs, or observability dashboard

**Rationale:** Agent behavior is non-deterministic. Observability is essential for debugging, performance analysis, and understanding agent decision-making.

### VI. Persistence and State Management

**Threads and memory are first-class concerns.** Multi-turn conversations and context persistence MUST be demonstrated for all agent types.

**Requirements:**

- AgentThread serialization/deserialization is tested for all agent types
- Memory providers (ContextProvider/AIContextProvider) are implemented and validated
- Stateful agents maintain context across runs (in-memory and service-backed)
- Thread IDs, checkpoint patterns, and resumption are explicitly covered

**Rationale:** Real-world agents maintain state. Understanding threads, memory, and persistence patterns is critical for production readiness.

### VII. Experimentation Over Premature Optimization

**Learn by doing. Iterate quickly.** Every sample prioritizes clarity and learnability over production-grade optimization.

**Requirements:**

- Samples use hardcoded configs initially; externalize to `.env` when agent becomes multi-file or requires DevUI CLI discovery
- `.env` files leverage DevUI auto-loading: placed in agent directory or parent entities directory
- "Hello World" equivalents exist for every major capability
- Refactoring is documented with before/after comparisons (e.g., single-file → DevUI-discoverable structure)
- YAGNI principle: do not add features until they are required by learning objectives

**Rationale:** This is a learning kit, not a production framework. Simple, clear examples accelerate understanding. DevUI's `.env` auto-loading enables progression from inline configs to externalized settings without configuration complexity. Complexity can be layered in advanced sections.

### VIII. Linear Code Over Abstraction (NON-NEGOTIABLE)

**Code reads top-to-bottom like a script.** Learning samples MUST NOT hide concepts behind excessive abstraction, helper classes, or SOLID principles. The goal is SDK mastery, not language mastery.

**Requirements:**

- Samples are self-contained in a single file/method when possible
- No jumping between classes, methods, or files to understand a concept
- Each sample demonstrates ONE Agent Framework concept clearly
- Avoid helper classes, base classes, and factories unless they are part of the SDK itself
- Code flows linearly: setup → create agent → run → observe results
- AI-generated abstractions (builders, managers, coordinators) are prohibited in learning samples

**Rationale:** When AI tools generate code, they reflexively add abstraction layers that obscure the actual SDK usage. Learners need to see the **raw SDK patterns** without organizational scaffolding. Master the framework first; apply software engineering principles later in production code.

## Learning Objectives

**Primary Goal:** Master the Microsoft Agent Framework by systematically exploring all documented capabilities in both C# and Python.

**Structured Learning Path:**

1. **Agents** - Create, run, test all agent types (ChatClient, Azure AI, OpenAI)
2. **Tools** - Function tools, code interpreter, file search, MCP tools, OpenAPI
3. **Memory** - ContextProviders, persistent state, thread management
4. **Workflows** - Sequential, concurrent, fan-out/fan-in, conditional routing
5. **Dev UI** - Interactive testing, debugging, validation
6. **Observability** - Telemetry, tracing, LLM event capture
7. **Integration** - Aspire hosting, deployment patterns, production readiness

**Documentation Alignment:** Folder structure mirrors the official Microsoft Learn documentation structure for discoverability and reference.

## Folder Structure and Organization

**Folder structure MUST align with DevUI discovery patterns and Microsoft Learn documentation** to facilitate cross-referencing, learning, and rapid testing.

**Required Top-Level Folders:**

- `/agents/` - Agent type samples (chat-client, azure-ai, openai-assistants, responses, custom)
- `/agents/tools/` - Function tools, code interpreter, file search, MCP, OpenAPI
- `/agents/memory/` - ContextProviders, thread persistence, memory patterns
- `/workflows/` - Workflow orchestration samples (sequential, concurrent, magentic)
- `/workflows/patterns/` - Specific patterns (fan-out/fan-in, conditional, visualization)
- `/dev-ui/` - DevUI configuration, testing guides, sample sessions
- `/tests/` - Unit and integration tests for all samples
- `/docs/` - Learning notes, architecture diagrams, decision logs

**DevUI-Compatible Agent/Workflow Structure:**

Each agent or workflow MUST be organized for DevUI discovery following this pattern:

```
agents/
├── hello_agent/
│   ├── __init__.py      # MUST export: from .agent import agent; __all__ = ["agent"]
│   ├── agent.py         # REQUIRED: Implementation with agent = AzureAIAgentClient(...).create_agent(...)
│   ├── .env             # Optional: API keys, config vars (auto-loaded by DevUI)
│   └── README.md        # Mandatory: learning objective, usage, links to docs
└── .env                 # Optional: shared environment variables
```

**Critical Pattern - Two-File Structure:**

1. **`agent.py`** (Implementation file):
   ```python
   from agent_framework.azure import AzureAIAgentClient
   from azure.identity.aio import AzureCliCredential
   
   credential = AzureCliCredential()
   agent = AzureAIAgentClient(
       project_endpoint="https://...",
       model_deployment_name="gpt-5",
       async_credential=credential
   ).create_agent(
       instructions="You are a helpful assistant.",
       name="AzureOpenAIChatCompletionAgent"
   )
   ```

2. **`__init__.py`** (Export file):
   ```python
   """Agent module exports for DevUI discovery"""
   from .agent import agent
   __all__ = ["agent"]
   ```

**Key Requirements for DevUI Discovery:**

1. **Two-File Pattern (REQUIRED)**: 
   - `agent.py` contains implementation with module-level `agent` variable
   - `__init__.py` imports and exports the agent for DevUI discovery
   - This follows Python best practices and enables clean module organization
2. **Async Credentials**: Use `azure.identity.aio.AzureCliCredential` with `async_credential` parameter
3. **Module-Level Export**: Agent must be created at module level (not inside functions) for DevUI to discover
4. **Environment Variables**: `.env` files are auto-loaded by DevUI (per-agent or shared parent directory)
5. **Naming Convention**: Directory names become entity IDs in DevUI (use snake_case: `hello_agent`, `my_workflow`)
6. **Self-Contained Principle**: Each agent directory is independently testable via programmatic `serve()` or CLI discovery

**Language-Specific Structure:**

**Python (DevUI Multi-Agent Discovery)**:
- Agents in `/agents/<agent_name>/` with two-file pattern (`agent.py` + `__init__.py`)
- DevUI CLI discovers all agents: `devui ./agents --port 8080 --tracing`
- Each agent independently testable via programmatic `serve()` or CLI discovery
- `.env` files auto-loaded per agent or from parent `/agents/` directory
- Directory names become entity IDs (snake_case: `hello_agent`, `azure_foundry_agent`)

**C# (Aspire Orchestration with Microservices Architecture)**:
- **AppHost** (`AgentFramework.AppHost`): Main orchestration entry point, manages service discovery and health checks
- **Blazor Frontend** (`AgentFramework.Web`): Shared UI consuming all agent APIs (analogous to Python's DevUI)
- **Agent API Services** (`AgentFramework.<AgentName>/`): Each learning scenario is a separate Web API project
  - `AgentFramework.AzureOpenAIChatCompletionAgent/` - Teaches ChatClientAgent + Microsoft.Extensions.AI pattern
  - `AgentFramework.AzureFoundryAgent/` - Teaches Azure AI Foundry integration with comprehensive error handling
  - Each API service exposes `/chat` endpoint, health checks, and OpenAPI spec
- **Configuration**: User secrets per project (`dotnet user-secrets set`), NOT `.env` files (.NET best practice)
- **Silo'd Patterns**: Each API demonstrates different DI patterns, error handling strategies, middleware configurations
- **ServiceDefaults**: Shared health checks, OpenTelemetry, service discovery via `builder.AddServiceDefaults()`

**C# Architecture Rationale**:
- Mirrors Python's multi-agent pattern: AppHost orchestrates like DevUI CLI discovers
- Microservices enable clear learning boundaries (one API = one agent concept)
- Blazor frontend provides unified testing interface (like DevUI aggregates Python agents)
- Production-ready: Web APIs deployable to Azure Container Apps, AKS, App Service
- Each project independently runnable for focused learning (e.g., `dotnet run --project AgentFramework.AzureOpenAIChatCompletionAgent`)

**Programmatic vs. CLI Launch:**

- **Programmatic** (Principle VIII compliance): Single-file samples use `serve(entities=[agent])` without directory structure
- **CLI-based** (multi-sample organization): Use DevUI directory structure for discovery via `devui ./agents --port 8080`

## Governance

**This constitution supersedes all other development practices** for this project. All contributions, samples, and documentation MUST comply with these principles.

**Amendment Process:**

1. Amendments require documented rationale aligned with Agent Framework best practices
2. Major changes (new principles, removed principles) require version bump (MAJOR)
3. Minor changes (expanded guidance, clarifications) require version bump (MINOR)
4. Typos and formatting fixes require version bump (PATCH)

**Compliance Validation:**

- All pull requests verify alignment with core principles (agent-first, dual-language parity, observability, linear code)
- Code reviews check for telemetry, Dev UI testing, and documentation completeness
- Samples without observability or Dev UI validation are rejected
- **Code reviews explicitly check for AI-generated abstraction patterns and reject them**

**Version Management:**

- Semantic versioning: MAJOR.MINOR.PATCH
- Version increments follow the rules above
- Each version change is logged in the Sync Impact Report (top of file)

**Version**: 1.2.1 | **Ratified**: 2025-10-07 | **Last Amended**: 2025-10-07
