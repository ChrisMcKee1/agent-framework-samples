# Feature Specification: Agent Framework DevUI Setup with Azure AI Foundry

**Feature Branch**: `001-setup-devui-pip`  
**Created**: 2025-10-07  
**Status**: Draft  
**Input**: User description: "Setup DevUI pip link to learn more is https://pypi.org/project/agent-framework-devui/ My AI Foundry Deployment is https://agents-foundry.services.ai.azure.com/api/projects/agents-project Model name is gpt-5 The CLI is already logged in so do not use API key instead use AzureCliCredential"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Basic DevUI Agent Testing (Priority: P1)

A learner wants to create a simple agent and test it immediately in the DevUI without deploying to Teams or configuring complex infrastructure. They should be able to write minimal code, run DevUI, and interact with their agent through a chat interface.

**Why this priority**: This is the core learning flow and the primary reason for using DevUI - rapid iteration without deployment overhead. It validates the entire end-to-end setup and must work before any advanced features.

**Independent Test**: Can be fully tested by creating a "Hello World" agent that echoes user input, launching DevUI, sending a message, and receiving a response. Delivers immediate validation that the environment is correctly configured.

**Acceptance Scenarios**:

1. **Given** Python environment with agent-framework-devui installed, **When** learner creates a basic agent with Azure AI Foundry configuration using AzureCliCredential, **Then** agent initializes successfully without authentication errors
2. **Given** a configured agent, **When** learner runs DevUI on default port 8080, **Then** DevUI launches and displays the chat interface at http://localhost:8080
3. **Given** DevUI is running, **When** learner sends "Hello" message through the chat interface, **Then** agent processes the message and returns a response within 5 seconds
4. **Given** an agent interaction, **When** learner views the DevUI console output, **Then** telemetry events (requests, responses, token usage) are visible for debugging

---

### User Story 2 - Azure AI Foundry Model Integration (Priority: P1)

A learner wants to connect their agent to the Azure AI Foundry deployment using the gpt-5 model without managing API keys manually. They should leverage the Azure CLI credential that's already authenticated on their machine.

**Why this priority**: This is the foundation for all agent interactions with LLMs. Without proper Azure AI Foundry integration using AzureCliCredential, no learning can proceed. It's P1 because it's a prerequisite for meaningful agent behavior.

**Independent Test**: Can be tested by creating an agent that calls the gpt-5 model endpoint with a simple prompt. Success means the agent receives a valid completion response without authentication errors.

**Acceptance Scenarios**:

1. **Given** Azure CLI is authenticated (az login completed), **When** agent initializes with AzureCliCredential pointing to https://agents-foundry.services.ai.azure.com/api/projects/agents-project, **Then** authentication succeeds using existing Azure CLI session
2. **Given** authenticated agent, **When** agent sends a prompt to gpt-5 model, **Then** model returns a valid completion response
3. **Given** model interaction, **When** learner inspects telemetry, **Then** LLM/GenAI telemetry events show token counts, model name (gpt-5), and request duration

---

### User Story 3 - Configuration Documentation and Reference (Priority: P2)

A learner needs clear documentation showing the exact configuration parameters for DevUI and Azure AI Foundry integration, with working examples for both C# and Python that follow Principle VIII (Linear Code Over Abstraction).

**Why this priority**: Good documentation accelerates learning and reduces trial-and-error. It's P2 because learners can technically figure out configuration through experimentation, but documentation significantly improves the experience.

**Independent Test**: Can be tested by following the documentation from scratch without prior knowledge. Success means a new learner can set up DevUI and Azure AI Foundry integration in under 15 minutes using only the provided documentation.

**Acceptance Scenarios**:

1. **Given** a fresh Python environment, **When** learner follows the setup documentation, **Then** they successfully install agent-framework-devui from PyPI (https://pypi.org/project/agent-framework-devui/)
2. **Given** setup documentation, **When** learner copies the Azure AI Foundry configuration example, **Then** the code is self-contained in a single file, reads top-to-bottom, and includes explicit comments for each configuration parameter
3. **Given** configuration examples, **When** learner compares C# and Python versions, **Then** both examples demonstrate identical capabilities (agent creation, DevUI launch, Azure AI Foundry connection) with language-specific idioms explained

---

### User Story 4 - Telemetry and Observability in DevUI (Priority: P3)

A learner wants to understand what their agent is doing internally by viewing telemetry events directly in the DevUI console or logs, including LLM token usage, request/response traces, and execution time.

**Why this priority**: Observability is important for understanding agent behavior, but basic functionality can work without detailed telemetry visibility. It's P3 because learners can initially test agents without deep observability, adding it later as they become more sophisticated.

**Independent Test**: Can be tested by running an agent interaction and verifying that structured telemetry events are emitted to the console with key metrics (timestamp, event type, token count, duration). Delivers visibility into agent internals for debugging and learning.

**Acceptance Scenarios**:

1. **Given** DevUI is running with an agent, **When** learner enables OpenTelemetry in the agent configuration, **Then** telemetry events appear in the console output
2. **Given** an agent call to gpt-5, **When** learner inspects telemetry, **Then** LLM-specific events show prompt tokens, completion tokens, total tokens, and model name
3. **Given** telemetry output, **When** learner filters for AgentRunUpdateEvent, **Then** they see the full lifecycle of agent execution from start to completion

---

### Edge Cases

- What happens when Azure CLI session expires while DevUI is running?
  - **Expected**: Agent should fail gracefully with clear authentication error message prompting re-authentication with `az login`
- What happens when the AI Foundry endpoint is unreachable (network issue, service down)?
  - **Expected**: Agent should timeout after reasonable period (30 seconds) with clear error message distinguishing network issues from authentication issues
- What happens when learner tries to use a model name that doesn't exist in the deployment (e.g., typo "gpt-55")?
  - **Expected**: Agent initialization or first call should fail with clear error indicating model not found, listing available models if possible
- What happens when multiple DevUI instances try to run on the same port 8080?
  - **Expected**: Second instance should fail to start with clear error message indicating port already in use, suggesting alternative port configuration via `--port` flag
- What happens when learner forgets to run `az login` before starting the agent?
  - **Expected**: Agent initialization should fail immediately with clear message: "Azure CLI not authenticated. Run 'az login' first."

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a Python package installable via pip from https://pypi.org/project/agent-framework-devui/
- **FR-002**: Agent configuration MUST support Azure AI Foundry endpoint (https://agents-foundry.services.ai.azure.com/api/projects/agents-project) with explicit project path
- **FR-003**: Authentication MUST use AzureCliCredential from Azure Identity library, leveraging existing Azure CLI session (az login)
- **FR-004**: Agent configuration MUST specify model name (gpt-5) for LLM interactions
- **FR-005**: DevUI MUST launch on port 8080 (default) and provide a web-based chat interface for agent testing
- **FR-006**: Agent interactions MUST emit OpenTelemetry events for debugging and learning purposes
- **FR-007**: Sample code MUST follow Principle VIII (Linear Code Over Abstraction): self-contained, single-file, top-to-bottom readable
- **FR-008**: Python and C# implementations MUST achieve functional parity (Principle II: Dual-Language Parity)
- **FR-009**: DevUI launch and agent configuration MUST be validated through DevUI before considering the setup complete (Principle IV: Dev UI Testing as Continuous Validation)
- **FR-010**: Documentation MUST include links to PyPI package (https://pypi.org/project/agent-framework-devui/) and Azure AI Foundry configuration guidance

### Key Entities

- **Agent**: Represents a conversational AI component configured with Azure AI Foundry endpoint, model name, and credential provider
- **DevUI Configuration**: Settings for launching the DevUI testing interface (port, host, agent instance)
- **Azure AI Foundry Deployment**: Azure-hosted LLM service endpoint with project scope and model availability
- **Telemetry Event**: Observable data emitted during agent execution (LLM calls, token usage, timing, errors)

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Learners can install agent-framework-devui package and create a working agent configuration in under 10 minutes following documentation
- **SC-002**: Agent successfully authenticates to Azure AI Foundry using AzureCliCredential without requiring manual API key management
- **SC-003**: DevUI launches and responds to user messages with gpt-5 model completions in under 5 seconds per interaction
- **SC-004**: 100% of agent interactions emit visible telemetry events showing token usage and execution time
- **SC-005**: Sample code is self-contained in a single Python file under 100 lines, readable top-to-bottom without jumping between files
- **SC-006**: Learners can test agent behavior interactively through DevUI without deploying to Teams or external infrastructure
- **SC-007**: Both C# and Python samples demonstrate identical capabilities (agent creation, DevUI launch, Azure AI Foundry connection)

## Dependencies

- **External Dependencies**:
  - Python 3.9-3.11 environment
  - `agent-framework-devui` PyPI package (https://pypi.org/project/agent-framework-devui/) - install with `--pre` flag for pre-release
  - `agent-framework` Python SDK
  - `azure-identity` package for AzureCliCredential
  - Azure CLI installed and authenticated (`az login` completed)
  - Azure AI Foundry deployment accessible at https://agents-foundry.services.ai.azure.com/api/projects/agents-project
  - Access to gpt-5 model in the specified Azure AI Foundry project

- **Internal Dependencies**:
  - Constitution Principle VIII: Linear Code Over Abstraction (all samples must be script-like, self-contained)
  - Constitution Principle II: Dual-Language Parity (C# implementation must match Python functionality)
  - Constitution Principle IV: Dev UI Testing as Continuous Validation (DevUI is the primary testing interface)
  - Constitution Principle V: Observability and Telemetry (OpenTelemetry must be enabled)

## Assumptions

- Azure CLI is already installed and authenticated on the learner's machine (as stated in user input: "The CLI is already logged in")
- Learners have network access to Azure AI Foundry endpoint (no firewall/proxy issues)
- The gpt-5 model exists and is deployed in the specified Azure AI Foundry project with appropriate permissions
- DevUI port 8080 is available and not blocked by firewall
- Learners have basic Python knowledge (pip, virtual environments) but are new to Microsoft Agent Framework
- Sample code prioritizes learning clarity over production best practices (per Constitution Principle VII: Experimentation Over Premature Optimization)

## Out of Scope

- Multi-agent workflows (covered in separate learning modules per Constitution folder structure)
- Custom tool integration (covered in /agents/tools/ learning path)
- Production deployment patterns (covered in /docs/ integration section)
- Azure AI Foundry deployment provisioning (assumes deployment already exists)
- API key authentication methods (explicitly excluded per user requirement: "do not use API key instead use AzureCliCredential")
- Teams or Microsoft 365 Copilot integration (DevUI is for local testing only)
- Advanced memory and state management patterns (covered in /agents/memory/ learning path)

## Notes

This specification is intentionally focused on the minimal viable setup to enable rapid learning iteration. The DevUI serves as the primary testing interface (per Constitution Principle IV) and all code samples must follow Principle VIII (Linear Code Over Abstraction) to ensure learners see raw SDK patterns without organizational scaffolding.

The requirement to use AzureCliCredential instead of API keys reflects a learning-focused approach: learners should understand Azure authentication patterns without managing secrets locally during initial experimentation.
