<!--
SYNC IMPACT REPORT
==================
Version: 1.0.0 → 1.1.0
Modified: Added Principle VIII - Linear Code Over Abstraction

Added Sections:
- Principle VIII: Linear Code Over Abstraction (NON-NEGOTIABLE)
- Requirement to avoid AI-generated helper classes and abstractions
- Mandate for self-contained, top-to-bottom readable code
- Focus on SDK mastery over language patterns

Modified Sections:
- Updated principle count from 7 to 8 principles
- Learning objectives emphasize linear learning progression

Rationale:
- AI code generation tools (Copilot, ChatGPT, etc.) reflexively add abstraction
- Learners struggle when jumping between classes/methods to understand one concept
- SDK patterns are obscured by organizational scaffolding
- Need to master the framework itself, not software engineering principles

Templates Requiring Updates:
⚠ .specify/templates/plan-template.md - Add Agent Framework specific plan sections
⚠ .specify/templates/spec-template.md - Add agent/workflow specification templates
⚠ .specify/templates/tasks-template.md - Add agent/workflow task categories
⚠ All template files - Add guidance to avoid abstraction in learning samples

Previous Version Info:
Version: 0.0.0 → 1.0.0 (Initial constitution creation)
Added: All core principles (7 principles), Learning objectives, Folder structure, Governance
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

- Dev UI is configured and operational for both C# and Python projects
- Agents are validated interactively in Dev UI during development
- Dev UI test sessions are documented (screenshots, conversation logs)
- No agent is considered "complete" until tested in Dev UI

**Rationale:** The Agent Framework provides Dev UI specifically for rapid testing without deployment overhead. Leveraging it ensures agents work as expected before Teams/Copilot integration.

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

- Samples use hardcoded configs initially; externalize only when needed
- "Hello World" equivalents exist for every major capability
- Refactoring is documented with before/after comparisons
- YAGNI principle: do not add features until they are required by learning objectives

**Rationale:** This is a learning kit, not a production framework. Simple, clear examples accelerate understanding. Complexity can be layered in advanced sections.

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

**Folder structure MUST align with Microsoft Learn documentation** to facilitate cross-referencing and learning.

**Required Top-Level Folders:**

- /agents/ - Agent type samples (chat-client, azure-ai, openai-assistants, responses, custom)
- /agents/tools/ - Function tools, code interpreter, file search, MCP, OpenAPI
- /agents/memory/ - ContextProviders, thread persistence, memory patterns
- /workflows/ - Workflow orchestration samples (sequential, concurrent, magentic)
- /workflows/patterns/ - Specific patterns (fan-out/fan-in, conditional, visualization)
- /dev-ui/ - Dev UI configuration, testing guides, sample sessions
- /tests/ - Unit and integration tests for all samples
- /docs/ - Learning notes, architecture diagrams, decision logs

**Language-Specific Structure:**

- Each major folder contains /csharp/ and /python/ subfolders
- Shared utilities and configs live in /shared/
- README files in each folder explain the learning objective and link to Microsoft Learn docs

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

**Version**: 1.1.0 | **Ratified**: 2025-10-07 | **Last Amended**: 2025-10-07
