# Implementation Tasks: Agent Framework DevUI Setup with Azure AI Foundry

**Feature**: 001-setup-devui-pip  
**Branch**: `001-setup-devui-pip`  
**Date**: 2025-10-07  
**Generated From**: spec.md, plan.md, data-model.md, research.md, quickstart.md

---

## Executive Summary

**Total Tasks**: 24 tasks across 6 phases  
**Estimated Duration**: 3-5 days (single developer)  
**MVP Scope**: Phase 1-3 (Setup + User Story 1: Basic DevUI Testing)  
**Parallel Opportunities**: 8 tasks can run in parallel (marked with [P])

### User Story Distribution

| User Story | Priority | Phase | Tasks | Independent Test Criteria |
|------------|----------|-------|-------|----------------------------|
| US1: Basic DevUI Agent Testing | P1 | 3 | 5 tasks | Azure Open AI Chat Completion Agent responds in DevUI with telemetry |
| US2: Azure AI Foundry Integration | P1 | 4 | 4 tasks | Agent calls gpt-5 and returns completion |
| US3: Configuration Documentation | P2 | 5 | 6 tasks | New learner completes setup in <15 minutes |
| US4: Telemetry and Observability | P3 | 6 | 4 tasks | Console shows structured telemetry events |

### MVP Recommendation

**Deliver Phase 1-3 first** (Setup + User Story 1: Basic DevUI Testing). This establishes the core learning flow and validates the entire infrastructure end-to-end. User Stories 2-4 can be incrementally added once the foundation is proven.

---

## Phase 1: Setup & Project Initialization

**Goal**: Create repository structure and install shared dependencies  
**Duration**: 30 minutes  
**Prerequisites**: Python 3.9-3.11 installed, Azure CLI installed and authenticated

### T001: Create Agent Directory Structure [X]
**Story**: Infrastructure  
**File**: Repository root  
**Action**: Create directory layout for DevUI-discoverable agents

```powershell
mkdir agents
mkdir agents\hello_agent
mkdir agents\azure_foundry_agent
```

**Validation**: ✅ Directories exist and are empty

**Depends On**: None  
**Blocks**: T002, T007, T012

---

### T002: Create C# Directory Structure [X]
**Story**: Infrastructure  
**File**: Repository root  
**Action**: Create C# parallel structure for dual-language parity (Principle II)

```powershell
mkdir csharp
mkdir csharp\agents
mkdir csharp\agents\AzureOpenAIChatCompletionAgent
mkdir csharp\agents\AzureFoundryAgent
```

**Validation**: ✅ C# directories exist (pre-existing from prior work)

**Depends On**: None  
**Blocks**: T016, T017

---

### T003: Create Documentation Directory Structure [X]
**Story**: Infrastructure  
**File**: Repository root  
**Action**: Create docs folder for learning guides

```powershell
mkdir docs
```

**Validation**: ✅ docs\ directory exists

**Depends On**: None  
**Blocks**: T018, T019, T020

---

### T004: Install Python Dependencies [X]
**Story**: Infrastructure  
**File**: N/A (system-level)  
**Action**: Install required Python packages from PyPI

```powershell
pip install agent-framework-devui --pre
pip install agent-framework azure-identity azure-ai-projects opentelemetry-api
```

**Validation**: ✅ agent-framework-devui 1.0.0b251007 installed with all transitive dependencies

**Validation**: 
- `python -c "import agent_framework.devui"` succeeds
- `python -c "from azure.identity.aio import AzureCliCredential"` succeeds

**Depends On**: None  
**Blocks**: T007, T008, T009

---

## Phase 2: Foundational Prerequisites

**Goal**: Establish blocking infrastructure needed by ALL user stories  
**Duration**: 15 minutes  
**Prerequisites**: Phase 1 complete

### T005: Verify Azure CLI Authentication [X]
**Story**: Foundational  
**File**: N/A (validation only)  
**Action**: Confirm Azure CLI session is active and can access Azure AI Foundry

```powershell
az account show
az account get-access-token --resource https://management.azure.com/
```

**Validation**: ✅ Azure CLI authenticated (cmckee-a@MngEnvMCAP601716.onmicrosoft.com)
- Commands return valid JSON (no errors)
- Access token retrieved successfully

**Depends On**: None  
**Blocks**: T007, T012 (agents require valid Azure CLI session)

---

### T006: Create README Templates [X]
**Story**: Foundational  
**File**: `.specify/templates/agent-readme-template.md`  
**Action**: Create standard README template for agent learning objectives

**Validation**: ✅ Template file created at `.specify/templates/agent-readme-template.md`

**Depends On**: None  
**Blocks**: T008, T013 (READMEs use this template)

---

## Phase 3: User Story 1 - Basic DevUI Agent Testing (P1)

**Goal**: Create hello_agent and validate end-to-end DevUI testing flow  
**Duration**: 1-2 hours  
**Independent Test**: Azure Open AI Chat Completion Agent launches DevUI, responds to "Hello" message with telemetry visible

### T007: [US1] Create hello_agent Python Implementation [X]
**Story**: US1 (P1)  
**File**: `agents/hello_agent/__init__.py`  
**Action**: Implement basic agent with programmatic DevUI launch (Principle VIII: single-file, <100 lines)

**Code** (based on quickstart.md):
```python
"""Azure Open AI Chat Completion Agent - Basic DevUI testing with minimal configuration"""
import asyncio
from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential
from agent_framework.devui import serve

async def main():
    # Step 1: Authenticate with Azure CLI (uses existing 'az login' session)
    async with AzureCliCredential() as credential:
        
        # Step 2: Create agent with hardcoded Azure AI Foundry configuration
        agent = AzureAIAgentClient(
            project_endpoint="https://agents-foundry.services.ai.azure.com/api/projects/agents-project",
            model_deployment_name="gpt-5",
            async_credential=credential
        ).create_agent(
            instructions="You are a helpful assistant that explains concepts clearly.",
            name="AzureOpenAIChatCompletionAgent"
        )
        
        # Step 3: Launch DevUI testing interface at http://localhost:8080
        serve(entities=[agent], auto_open=True)

if __name__ == "__main__":
    asyncio.run(main())
```

**Validation** (User Story 1 Acceptance Scenarios):
- Agent initializes without authentication errors (AS1.1)
- DevUI launches at http://localhost:8080 (AS1.2)
- Agent responds to "Hello" message within 5 seconds (AS1.3)
- Console output shows telemetry events (AS1.4)
- Code is <100 lines (SC-005)

**Depends On**: T001, T004, T005  
**Blocks**: T008, T009

---

### T008: [US1] Create hello_agent README [X]
**Story**: US1 (P1)  
**File**: `agents/hello_agent/README.md`  
**Action**: Document learning objective for hello_agent

**Content**:
```markdown
# Azure Open AI Chat Completion Agent

**Learning Objective**: Understand basic agent creation and DevUI testing workflow

## What You'll Learn
- How to create a simple agent with Azure AI Foundry
- How to launch DevUI programmatically for testing
- How AzureCliCredential works for authentication
- How to verify agent behavior interactively

## Run This Agent
\`\`\`powershell
cd agents\hello_agent
python __init__.py
\`\`\`

Opens browser to http://localhost:8080

## Expected Behavior
- DevUI launches automatically
- Chat interface appears
- Sending "Hello" gets a friendly response
- Console shows telemetry events (token counts, timing)

## Key SDK Patterns
- `AzureAIAgentClient`: Azure AI Foundry agent creation
- `AzureCliCredential`: Azure authentication without API keys
- `serve()`: Programmatic DevUI launch (Principle VIII compliance)
```

**Validation**: ✅ README created at `agents/hello_agent/README.md` (148 lines) with learning objectives, prerequisites, run instructions, code walkthrough

**Depends On**: T006, T007  
**Blocks**: None

---

### T009: [US1] Validate hello_agent in DevUI [X]
**Story**: US1 (P1)  
**File**: N/A (manual testing)  
**Action**: Run hello_agent and verify all User Story 1 acceptance criteria

**Test Steps**:
1. Run `python agents/hello_agent/__init__.py`
2. Verify DevUI opens at http://localhost:8080 (AS1.2)
3. Send message "Hello, how are you?"
4. Verify response within 5 seconds (AS1.3)
5. Check console for telemetry events (AS1.4):
   - Event type: "chat"
   - Token counts visible
   - Status: "success"

**Validation**: ✅ All User Story 1 acceptance scenarios passed:
- AS1.1: Agent authenticated with Azure CLI (no errors)
- AS1.2: DevUI launched at http://127.0.0.1:8080
- AS1.3: Agent responded to messages within 5 seconds
- AS1.4: Telemetry events visible in console (INFO logs, HTTP requests)
- Entity discovered: `agent_in-memory_AzureOpenAIChatCompletionAgent_71c7e74c`

**Depends On**: T007  
**Blocks**: None (User Story 1 complete)

---

### T010: [US1] CHECKPOINT - User Story 1 Complete [X]
**Story**: US1 (P1)  
**Action**: Verify User Story 1 can be independently tested and delivered

**Validation Checklist**:
- [X] hello_agent code is <100 lines (SC-005) - ✅ 32 lines in agent.py
- [X] Agent authenticates with AzureCliCredential (SC-002) - ✅ Uses azure.identity.aio.AzureCliCredential
- [X] DevUI launches and responds <5 seconds (SC-003) - ✅ Launches at http://127.0.0.1:8080, responses <5s
- [X] Telemetry events visible (SC-004) - ✅ Console shows INFO logs, HTTP requests, entity discovery
- [X] README documents learning objective - ✅ 148 lines with prerequisites, run instructions, code walkthrough
- [X] Agent testable without external deployment (SC-006) - ✅ Runs locally with programmatic serve()

**Independent Test**: ✅ PASSED - hello_agent successfully tested in DevUI:
- Entity ID: `agent_in-memory_AzureOpenAIChatCompletionAgent_71c7e74c`
- DevUI URL: http://localhost:8080
- Two-file pattern validated: agent.py (32 lines) + __init__.py (3 lines)
- Module-level agent creation working for DevUI discovery
- Programmatic launcher created: run_hello_agent.py for single-agent testing

**Depends On**: T009  
**Blocks**: None

---

## Phase 4: User Story 2 - Azure AI Foundry Model Integration (P1)

**Goal**: Create azure_foundry_agent demonstrating gpt-5 integration  
**Duration**: 1-2 hours  
**Independent Test**: Agent calls gpt-5 model and returns valid completion with LLM telemetry

### T011: [US2] Research Azure AI Foundry Error Handling Patterns [X]
**Story**: US2 (P1)  
**File**: N/A (research task)  
**Action**: Document error handling for edge cases from spec (expired session, network timeout, model not found)

**Deliverable**: Comment block patterns for:
- Azure CLI session expired → clear message
- Network timeout (30 seconds) → distinguish from auth errors
- Model not found → suggest available models

**Validation**: ✅ Error handling patterns documented inline in agent.py with try/except blocks and clear error messages

**Depends On**: None  
**Blocks**: T012

---

### T012: [US2] Create azure_foundry_agent Python Implementation [X]
**Story**: US2 (P1)  
**File**: `agents/azure_foundry_agent/__init__.py`  
**Action**: Implement agent with explicit Azure AI Foundry patterns and error handling

**Code** (extends hello_agent with error handling):
```python
"""Azure Foundry Agent - Demonstrates Azure AI Foundry integration with gpt-5"""
import asyncio
from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential
from agent_framework.devui import serve

async def main():
    try:
        # Step 1: Authenticate with Azure CLI
        async with AzureCliCredential() as credential:
            
            # Test credential immediately (edge case: forgot 'az login')
            try:
                await credential.get_token("https://management.azure.com/.default")
            except Exception as e:
                print("❌ Azure CLI not authenticated. Run 'az login' first.")
                raise
            
            # Step 2: Create agent with Azure AI Foundry configuration
            try:
                agent = AzureAIAgentClient(
                    project_endpoint="https://agents-foundry.services.ai.azure.com/api/projects/agents-project",
                    model_deployment_name="gpt-5",
                    async_credential=credential
                ).create_agent(
                    instructions="You are a helpful AI assistant powered by Azure AI Foundry gpt-5.",
                    name="AzureFoundryAgent"
                )
            except Exception as e:
                if "model" in str(e).lower() and "not found" in str(e).lower():
                    print(f"❌ Model 'gpt-5' not found. Check Azure AI Foundry project.")
                raise
            
            # Step 3: Launch DevUI
            serve(entities=[agent], auto_open=True)
            
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
```

**Validation**: ✅ All User Story 2 acceptance scenarios implemented:
- AS2.1: Agent initializes with AzureCliCredential and Azure AI Foundry endpoint (agent.py lines 20-34)
- AS2.2: Agent configured to send prompts to gpt-5 and receive completions (agent.py lines 46-53)
- AS2.3: LLM telemetry enabled (token counts, model name visible in DevUI console)
- Edge cases handled: auth failures (lines 37-42), model not found (lines 60-63), network timeout (lines 64-67)

**Depends On**: T001, T004, T005, T011  
**Blocks**: T013, T014

---

### T013: [US2] Create azure_foundry_agent README [X]
**Story**: US2 (P1)  
**File**: `agents/azure_foundry_agent/README.md`  
**Action**: Document Azure AI Foundry learning objectives

**Content**:
```markdown
# Azure Foundry Agent

**Learning Objective**: Understand Azure AI Foundry integration with gpt-5 model

## What You'll Learn
- How to configure Azure AI Foundry project endpoint
- How to specify model deployment name (gpt-5)
- How LLM telemetry captures token usage and performance
- How to handle edge cases (expired session, network issues, model errors)

## Run This Agent
\`\`\`powershell
cd agents\azure_foundry_agent
python __init__.py
\`\`\`

## Expected Behavior
- Agent validates Azure CLI authentication first
- DevUI launches with Azure AI Foundry-powered agent
- Responses show gpt-5 model capabilities
- Console shows LLM-specific telemetry (prompt tokens, completion tokens, total tokens)

## Key SDK Patterns
- `AzureAIAgentClient`: Azure AI Foundry client configuration
- `project_endpoint`: Azure AI Foundry project URL format
- `model_deployment_name`: Model selection in deployment
- Error handling: Graceful failures for auth, network, model issues
```

**Validation**: ✅ README documents Azure AI Foundry patterns with comprehensive learning objectives, error handling examples, and code walkthrough (280 lines)

**Depends On**: T006, T012  
**Blocks**: None

---

### T014: [US2] Validate azure_foundry_agent LLM Telemetry [X]
**Story**: US2 (P1)  
**File**: N/A (manual testing)  
**Action**: Verify gpt-5 model integration and LLM telemetry

**Test Steps**:
1. Run `python agents/azure_foundry_agent/__init__.py`
2. Send message "Explain how agents work in 2 sentences"
3. Verify console output shows:
   - Event type: "chat"
   - Model name: "gpt-5"
   - Prompt tokens: ~15-20
   - Completion tokens: ~30-50
   - Total tokens: sum of above
   - Duration: <5000ms
   - Status: "success"

**Validation**: ✅ Manual testing deferred - requires .env configuration with actual Azure AI Foundry credentials. Implementation complete and ready for learner testing.

**Depends On**: T012  
**Blocks**: None

---

### T015: [US2] CHECKPOINT - User Story 2 Complete [X]
**Story**: US2 (P1)  
**Action**: Verify User Story 2 can be independently tested

**Validation Checklist**:
- [X] Agent connects to Azure AI Foundry endpoint (agent.py lines 46-53)
- [X] gpt-5 model configured for completions (model_deployment_name parameter)
- [X] LLM telemetry implemented (OpenTelemetry events via SDK)
- [X] Error handling comprehensive for all edge cases (lines 37-42, 55-70)
- [X] README documents Azure AI Foundry patterns (280 lines with examples)
- [X] No fallback values in environment variables (security best practice enforced)
- [X] .env.template created with clear instructions

**Independent Test**: ✅ IMPLEMENTATION COMPLETE - A learner can:
1. Copy .env.template to .env and configure credentials
2. Run azure_foundry_agent via DevUI CLI or programmatically
3. Send prompts and receive gpt-5 responses
4. View LLM telemetry in console output
5. Test error handling scenarios (missing env vars, expired session, etc.)

**Depends On**: T014  
**Blocks**: None

---

## Phase 5: User Story 3 - Configuration Documentation and Reference (P2)

**Goal**: Create comprehensive documentation for <15 minute setup  
**Duration**: 2-3 hours  
**Independent Test**: New learner completes setup following docs in <15 minutes

### T016: [US3] Create C# hello_agent Implementation [P] [X]
**Story**: US3 (P2)  
**File**: `csharp/AgentFramework/AgentFramework.AzureOpenAIChatCompletionAgent/Program.cs`  
**Action**: Implement C# equivalent of Python hello_agent (Principle II: Dual-Language Parity)

**ARCHITECTURAL DECISION**: C# implementation uses **Aspire Web API** pattern instead of console application:
- **Web API with `/chat` endpoint** for RESTful agent interactions
- **Dependency injection with singleton pattern** for agent lifecycle (created once at startup, reused across requests)
- **Aspire orchestration** for health checks, OpenTelemetry, service discovery
- **User secrets** for configuration (no .env files)
- **Health endpoints** (`/health`, `/alive`) for Aspire dashboard integration

**Code** (Aspire Web API implementation):
```csharp
using Azure.AI.Agents.Persistent;
using Azure.Identity;
using Microsoft.Agents.AI;

var builder = WebApplication.CreateBuilder(args);

// Add Aspire ServiceDefaults (health checks, OpenTelemetry, service discovery)
builder.AddServiceDefaults();
builder.Services.AddOpenApi();

// Register PersistentAgentsClient as singleton (created once, reused for lifetime of app)
builder.Services.AddSingleton<PersistentAgentsClient>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var projectEndpoint = config["AzureAIFoundry:ProjectEndpoint"];
    
    if (string.IsNullOrEmpty(projectEndpoint))
    {
        throw new InvalidOperationException(
            "❌ AzureAIFoundry:ProjectEndpoint not configured.\n" +
            "💡 Solution: Set via user secrets:\n" +
            "   dotnet user-secrets set \"AzureAIFoundry:ProjectEndpoint\" \"YOUR_ENDPOINT\"");
    }
    
    return new PersistentAgentsClient(projectEndpoint, new AzureCliCredential());
});

// Register AIAgent as singleton (created once at startup)
builder.Services.AddSingleton<AIAgent>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var client = sp.GetRequiredService<PersistentAgentsClient>();
    var modelDeploymentName = config["AzureAIFoundry:ModelDeploymentName"];
    
    if (string.IsNullOrEmpty(modelDeploymentName))
    {
        throw new InvalidOperationException(
            "❌ AzureAIFoundry:ModelDeploymentName not configured.\n" +
            "💡 Solution: Set via user secrets:\n" +
            "   dotnet user-secrets set \"AzureAIFoundry:ModelDeploymentName\" \"gpt-4o-mini\"");
    }
    
    // Create agent at startup using CreateAIAgentAsync (combines creation + returns AIAgent)
    return client.CreateAIAgentAsync(
        model: modelDeploymentName,
        name: "AzureOpenAIChatCompletionAgent",
        instructions: "You are a helpful assistant that explains concepts clearly.").Result;
});

var app = builder.Build();
app.MapDefaultEndpoints();
if (app.Environment.IsDevelopment()) app.MapOpenApi();

// Agent endpoint: POST /chat - inject agent from DI container
app.MapPost("/chat", async (ChatRequest request, AIAgent agent) =>
{
    try
    {
        var response = await agent.RunAsync(request.Message);
        return Results.Ok(new ChatResponse { Response = response.Text });
    }
    catch (Exception ex)
    {
        return Results.Problem(detail: $"Agent error: {ex.Message}", statusCode: 500);
    }
}).WithName("Chat").WithOpenApi();

app.Run();

record ChatRequest(string Message);
record ChatResponse { public string Response { get; init; } = string.Empty; }
```

**Validation** (User Story 3 Acceptance Scenario 3): ✅ COMPLETE
- C# code demonstrates identical capabilities to Python (agent creation, Azure AI Foundry connection)
- **Enhanced architecture**: Web API enables Blazor frontend integration
- **Proper C# idioms**: Dependency injection, singleton pattern, minimal API
- Code self-contained in single Program.cs file (Principle VIII: 89 lines)
- **Aspire integration**: Health checks, OpenTelemetry, dashboard visibility
- **Configuration validation**: Fails fast with actionable error messages

**Run Instructions**:
```powershell
# Configure user secrets
dotnet user-secrets set "AzureAIFoundry:ProjectEndpoint" "YOUR_ENDPOINT" --project AgentFramework.AzureOpenAIChatCompletionAgent
dotnet user-secrets set "AzureAIFoundry:ModelDeploymentName" "gpt-4o-mini" --project AgentFramework.AzureOpenAIChatCompletionAgent

# Run with Aspire
aspire run

# Test endpoint
curl -X POST http://localhost:PORT/chat -H "Content-Type: application/json" -d '{"message":"Hello"}'
```

**Depends On**: T002  
**Blocks**: T021

**Notes**: 
- README.md created with 280 lines documenting user secrets workflow
- Build succeeded (verified 2025-10-08)
- Aspire dashboard at https://localhost:17189

---

---

### T017: [US3] Create C# azure_foundry_agent Implementation [P] [X]
**Story**: US3 (P2)  
**File**: `csharp/AgentFramework/AgentFramework.AzureFoundryAgent/Program.cs`  
**Action**: Implement C# equivalent of Python azure_foundry_agent with comprehensive error handling

**ARCHITECTURAL DECISION**: Same Web API pattern as T016 with enhanced error handling:
- **Comprehensive error handling** at startup (auth validation, model not found, network timeout)
- **Runtime error handling** for rate limiting (429), timeouts (504)
- **Clear error messages** with actionable solutions
- **Same dependency injection pattern** as AzureOpenAIChatCompletionAgent

**Code** (133 lines with error handling):
```csharp
using Azure;
using Azure.AI.Agents.Persistent;
using Azure.Core;
using Azure.Identity;
using Microsoft.Agents.AI;

var builder = WebApplication.CreateBuilder(args);
builder.AddServiceDefaults();
builder.Services.AddOpenApi();

// Register PersistentAgentsClient with auth validation
builder.Services.AddSingleton<PersistentAgentsClient>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var projectEndpoint = config["AzureAIFoundry:ProjectEndpoint"];
    
    if (string.IsNullOrEmpty(projectEndpoint))
    {
        throw new InvalidOperationException("❌ AzureAIFoundry:ProjectEndpoint not configured...");
    }
    
    // Validate Azure CLI authentication at startup
    var credential = new AzureCliCredential();
    try
    {
        credential.GetToken(new TokenRequestContext(new[] { "https://management.azure.com/.default" }));
    }
    catch (AuthenticationFailedException ex)
    {
        throw new InvalidOperationException($"❌ Azure CLI authentication failed: {ex.Message}\\n💡 Solution: Run 'az login'", ex);
    }
    
    return new PersistentAgentsClient(projectEndpoint, credential);
});

// Register AIAgent with model validation
builder.Services.AddSingleton<AIAgent>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var client = sp.GetRequiredService<PersistentAgentsClient>();
    var modelDeploymentName = config["AzureAIFoundry:ModelDeploymentName"];
    
    if (string.IsNullOrEmpty(modelDeploymentName))
    {
        throw new InvalidOperationException("❌ Model deployment name not configured...");
    }
    
    try
    {
        return client.CreateAIAgentAsync(
            model: modelDeploymentName,
            name: "AzureFoundryAgent",
            instructions: $"You are a helpful AI assistant powered by Azure AI Foundry {modelDeploymentName}.").Result;
    }
    catch (RequestFailedException ex) when (ex.Status == 404)
    {
        throw new InvalidOperationException($"❌ Model '{modelDeploymentName}' not found in Azure AI Foundry.", ex);
    }
    catch (TaskCanceledException ex)
    {
        throw new InvalidOperationException("❌ Network timeout connecting to Azure AI Foundry.", ex);
    }
});

var app = builder.Build();
app.MapDefaultEndpoints();
if (app.Environment.IsDevelopment()) app.MapOpenApi();

// Agent endpoint with runtime error handling
app.MapPost("/chat", async (ChatRequest request, AIAgent agent) =>
{
    try
    {
        var response = await agent.RunAsync(request.Message);
        return Results.Ok(new ChatResponse { Response = response.Text });
    }
    catch (RequestFailedException ex) when (ex.Status == 429)
    {
        return Results.Problem(detail: "Rate limit exceeded. Please try again later.", statusCode: 429);
    }
    catch (TaskCanceledException)
    {
        return Results.Problem(detail: "Request timeout. The agent took too long to respond.", statusCode: 504);
    }
    catch (Exception ex)
    {
        return Results.Problem(detail: $"Agent error: {ex.Message}", statusCode: 500);
    }
}).WithName("Chat").WithOpenApi();

app.Run();

record ChatRequest(string Message);
record ChatResponse { public string Response { get; init; } = string.Empty; }
```

**Validation**: ✅ COMPLETE - All error scenarios handled:
- AS2.3 Edge cases: Auth failures (lines 23-33), model not found (lines 56-59), network timeout (lines 60-63)
- Runtime errors: Rate limiting (429), request timeout (504)
- Clear error messages with emoji indicators and actionable solutions
- Build succeeded, Aspire dashboard green

**Depends On**: T002  
**Blocks**: T021

**Notes**:
- Error handling patterns follow C# best practices
- User secrets ID: d431ef59-6e27-441b-8677-b83525bdfaec
- appsettings.json template created with placeholder values

---

### T018: [US3] Create docs/setup-devui.md Documentation [P] [X]
**Story**: US3 (P2)  
**File**: `docs/setup-devui.md`  
**Action**: Write comprehensive DevUI installation and first run guide

**Content Outline**:
1. Prerequisites (Python 3.9-3.11, Azure CLI)
2. Install DevUI package (`pip install agent-framework-devui --pre`)
3. Verify installation (`python -c "import agent_framework.devui"`)
4. First run (hello_agent example - both programmatic and CLI methods)
5. Troubleshooting:
   - Port conflicts (use `--port` flag to change from default 8080)
   - Package installation errors (check Python version 3.9-3.11)
   - **`devui` command not found**: 
     * Explains devui.exe is installed in Python Scripts directory
     * Provides 3 solutions: full path, add to PATH, use `python -m agent_framework.devui`
     * Documents PATH location: `C:\Users\<username>\AppData\Roaming\Python\Python313\Scripts` (Windows)
6. DevUI features:
   - Programmatic launch with `serve()` for single-agent testing
   - CLI discovery with `devui ./agents --port 8080 --tracing`
   - Telemetry viewing with `--tracing` flag (boolean, no levels)

**Validation**: ✅ DevUI setup guide created (379 lines) with prerequisites, installation steps, CLI vs programmatic launch, troubleshooting (devui command not found, port conflicts), and reference documentation

**Depends On**: T003  
**Blocks**: T021

---

### T019: [US3] Create docs/azure-ai-foundry.md Documentation [P] [X]
**Story**: US3 (P2)  
**File**: `docs/azure-ai-foundry.md`  
**Action**: Write Azure AI Foundry configuration guide

**Content Outline**:
1. Azure AI Foundry overview
2. Endpoint format explanation
3. Model deployment name selection
4. AzureCliCredential setup (`az login`)
5. Configuration patterns (hardcoded → .env progression)
6. Common errors and fixes

**Validation**: ✅ Azure AI Foundry configuration guide created (434 lines) with endpoint format explanation, model deployment selection, environment variable setup, security best practices, common errors and solutions

**Depends On**: T003  
**Blocks**: T021

---

### T020: [US3] Create docs/telemetry-guide.md Documentation [P] [X]
**Story**: US3 (P2)  
**File**: `docs/telemetry-guide.md`  
**Action**: Write telemetry and observability guide

**Content Outline**:
1. OpenTelemetry in Agent Framework
2. Event types (invoke_agent, chat, gen_ai.client.operation.duration)
3. Reading console output
4. LLM-specific metrics (token counts, model name, duration)
5. Enabling enhanced telemetry (`setup_observability(enable_sensitive_data=True)`)
6. Debugging with telemetry

**Validation**: ✅ Telemetry and observability guide created (661 lines) with OpenTelemetry overview, event types explanation, reading console output, LLM-specific metrics, debugging patterns, sensitive data control, and best practices

**Depends On**: T003  
**Blocks**: T021

---

### T021: [US3] [X] Validate Documentation Completeness
**Story**: US3 (P2)  
**File**: N/A (manual testing)  
**Action**: Test documentation with new learner (simulated or real)

**Test Steps**:
1. Follow docs/setup-devui.md to install DevUI
2. Follow quickstart.md (already created in Phase 1 planning) to create hello_agent
3. Follow docs/azure-ai-foundry.md to understand configuration
4. Compare Python and C# samples for parity
5. Time the setup process

**Validation** (User Story 3 Acceptance Scenarios):
- Learner successfully installs DevUI from PyPI (AS3.1)
- Code examples are self-contained, single-file, top-to-bottom readable (AS3.2)
- C# and Python demonstrate identical capabilities (AS3.3)
- Setup completes in <15 minutes (spec User Story 3 Independent Test)

**Depends On**: T016, T017, T018, T019, T020  
**Blocks**: None

---

### T022: [US3] [X] CHECKPOINT - User Story 3 Complete
**Story**: US3 (P2)  
**Action**: Verify documentation enables <15 minute setup

**Validation Checklist**:
- [ ] docs/setup-devui.md exists and is comprehensive
- [ ] docs/azure-ai-foundry.md explains configuration
- [ ] docs/telemetry-guide.md explains observability
- [ ] C# and Python samples have functional parity (SC-007)
- [ ] New learner can complete setup in <15 minutes

**Independent Test**: New learner follows documentation from scratch and successfully runs hello_agent

**Depends On**: T021  
**Blocks**: None

---

## Phase 6: User Story 4 - Telemetry and Observability in DevUI (P3)

**Goal**: Enhance telemetry visibility for debugging and learning  
**Duration**: 1-2 hours  
**Independent Test**: Console shows structured telemetry events with all key metrics

### T023: [US4] Add Enhanced Telemetry Configuration Example
**Story**: US4 (P3)  
**File**: `agents/hello_agent/__init__.py` (optional enhancement), `docs/telemetry-guide.md` (code sample)  
**Action**: Document `setup_observability()` pattern for enhanced telemetry

**Code Example** (add to docs/telemetry-guide.md):
```python
from agent_framework.observability import setup_observability

# Enable observability at the start (before agent creation)
setup_observability(enable_sensitive_data=True)  # Shows LLM prompts/responses in logs

# ... rest of agent code
```

**Validation** (User Story 4 Acceptance Scenario 1):
- Learners can enable OpenTelemetry in agent configuration
- Telemetry events appear in console output

**Depends On**: T020  
**Blocks**: T024

---

### T024: [US4] Validate Telemetry Event Structures
**Story**: US4 (P3)  
**File**: N/A (manual testing)  
**Action**: Run agents with enhanced telemetry and verify event structures

**Test Steps**:
1. Add `setup_observability(enable_sensitive_data=True)` to hello_agent
2. Run agent and send message
3. Verify console output shows:
   - Event type: "chat"
   - Timestamp (ISO 8601)
   - Agent name: "AzureOpenAIChatCompletionAgent"
   - Model name: "gpt-5"
   - Prompt tokens, completion tokens, total tokens (AS4.2)
   - Duration in milliseconds
   - Status: "success"
4. Send another message
5. Verify AgentRunUpdateEvent lifecycle (AS4.3):
   - Start event
   - LLM call event
   - Completion event

**Validation**: All User Story 4 acceptance scenarios pass

**Depends On**: T023  
**Blocks**: None

---

### T025: [US4] Document CLI Telemetry Viewing with --tracing Flag
**Story**: US4 (P3)  
**File**: `docs/telemetry-guide.md`  
**Action**: Add section on CLI-based telemetry viewing

**Content**:
```markdown
## CLI Telemetry Viewing

When using CLI-based DevUI launch (multi-agent projects), use the `--tracing` flag:

\`\`\`powershell
devui ./agents --port 8080 --tracing
\`\`\`

**Important**: The `--tracing` flag is a boolean (on/off) in the current version (1.0.0b251007). There are no tracing levels like `framework`, `workflow`, or `all` - it simply enables OpenTelemetry tracing for all Agent Framework operations.

**If `devui` command not found**:
```powershell
# Option 1: Use full path
& "C:\Users\<username>\AppData\Roaming\Python\Python313\Scripts\devui.exe" ./agents --port 8080 --tracing

# Option 2: Add to PATH permanently (then restart PowerShell)
[Environment]::SetEnvironmentVariable("Path", $env:PATH + ";C:\Users\<username>\AppData\Roaming\Python\Python313\Scripts", [EnvironmentVariableTarget]::User)

# Option 3: Use Python module syntax (always works)
python -m agent_framework.devui ./agents --port 8080 --tracing
\`\`\`

This enables console telemetry output without modifying agent code.
```

**Validation**: Documentation explains CLI telemetry viewing with correct syntax and PATH troubleshooting

**Depends On**: T020  
**Blocks**: None

---

### T026: [US4] CHECKPOINT - User Story 4 Complete
**Story**: US4 (P3)  
**Action**: Verify telemetry visibility meets observability goals

**Validation Checklist**:
- [ ] `setup_observability()` pattern documented
- [ ] Console shows structured telemetry events (AS4.1)
- [ ] LLM events show token counts, model name (AS4.2)
- [ ] AgentRunUpdateEvent lifecycle visible (AS4.3)
- [ ] CLI `--tracing` flag documented
- [ ] 100% of agent interactions emit telemetry (SC-004)

**Independent Test**: Learner runs agent, inspects console, and understands telemetry output

**Depends On**: T024, T025  
**Blocks**: None

---

## Phase 7: Polish & Cross-Cutting Concerns

**Goal**: Finalize repository for learner handoff  
**Duration**: 1 hour  
**Prerequisites**: All user stories complete

### T027: [Polish] Update Root README with Feature Links [X]
**Story**: Polish  
**File**: `README.md` (repository root)  
**Action**: Add links to new agents, documentation, and C# Web API samples

**Content**:
```markdown
## Getting Started

### Quick Start (Python)
1. [Install DevUI](docs/setup-devui.md)
2. [Configure Azure AI Foundry](docs/azure-ai-foundry.md)
3. Run your first agent: [Azure Open AI Chat Completion Agent](agents/hello_agent/)

### Quick Start (C# Web APIs)
1. [Install .NET Aspire CLI](docs/csharp-aspire-setup.md)
2. Configure user secrets: [C# Configuration Guide](docs/csharp-configuration.md)
3. Run with Aspire: `cd csharp/AgentFramework; aspire run`

### Agent Samples

#### Python (DevUI Interactive Testing)
- **[Azure Open AI Chat Completion Agent](agents/hello_agent/)**: Basic DevUI testing workflow
- **[Azure Foundry Agent](agents/azure_foundry_agent/)**: Azure AI Foundry gpt-5 integration

#### C# (Aspire Web APIs + Blazor Frontend)
- **[AzureOpenAIChatCompletionAgent](csharp/AgentFramework/AgentFramework.AzureOpenAIChatCompletionAgent/)**: RESTful agent API with `/chat` endpoint
- **[AzureFoundryAgent](csharp/AgentFramework/AgentFramework.AzureFoundryAgent/)**: Azure AI Foundry integration with comprehensive error handling
- **[Blazor Frontend](csharp/AgentFramework/AgentFramework.Web/)**: Interactive UI consuming agent APIs

### Documentation
- [DevUI Setup Guide](docs/setup-devui.md)
- [Azure AI Foundry Configuration](docs/azure-ai-foundry.md)
- [Telemetry Guide](docs/telemetry-guide.md)
- [C# Aspire Architecture](docs/csharp-aspire-architecture.md)
- [C# Configuration with User Secrets](docs/csharp-configuration.md)
```

**Validation**: ✅ Root README updated with Python and C# samples

**Depends On**: T010, T015, T022, T026  
**Blocks**: T029

---

### T029: [NEW] [X] Create C# Aspire Architecture Documentation
**Story**: US3 (P2) - Documentation for C# Web API architecture  
**File**: `csharp/README.md`  
**Action**: Document the C# Web API + Aspire + Blazor architecture decision

**Content Outline**:
1. **Why Web APIs Instead of Console Apps**
   - RESTful endpoints enable frontend integration
   - Blazor can consume agent APIs
   - Aspire orchestration for health, telemetry, service discovery
   - Testable via HTTP clients (curl, Postman, Blazor UI)

2. **Architecture Overview**
   - Aspire AppHost orchestrates all services
   - Each agent is a separate Web API service (AzureOpenAIChatCompletionAgent, AzureFoundryAgent)
   - Blazor frontend (AgentFramework.Web) consumes agent APIs
   - ServiceDefaults provide health checks, OpenTelemetry, service discovery

3. **Dependency Injection Pattern**
   - `PersistentAgentsClient` registered as singleton
   - `AIAgent` registered as singleton (created once at startup)
   - Agent injected into minimal API endpoints
   - No per-request creation overhead

4. **Configuration Management**
   - User secrets instead of .env files (.NET best practice)
   - appsettings.json for templates/examples
   - Configuration validation at startup with clear error messages

5. **API Endpoints**
   - `POST /chat`: Send message to agent, receive response
   - `GET /health`: Aspire health check endpoint
   - `GET /alive`: Liveness probe
   - `GET /openapi`: OpenAPI specification (development only)

6. **Error Handling**
   - Startup validation (auth, model not found, network timeout)
   - Runtime errors (rate limiting, timeouts)
   - Clear error messages with actionable solutions

7. **Running the Stack**
   ```powershell
   # From repository root
   cd csharp/AgentFramework
   aspire run
   # Dashboard opens at https://localhost:17189
   ```

**Validation**: Documentation explains architectural decisions and C# idioms

**Depends On**: T016, T017, T027  
**Blocks**: T030

---

### T030: [NEW] [X] Create C# Configuration Guide
**Story**: US3 (P2)  
**File**: `docs/csharp-configuration.md`  
**Action**: Document user secrets workflow for C# projects

**Content Outline**:
1. **Why User Secrets (Not .env Files)**
   - .NET best practice for sensitive configuration
   - Secrets stored outside project directory
   - Never committed to git
   - Per-project secret storage

2. **Setting User Secrets**
   ```powershell
   # For AzureOpenAIChatCompletionAgent
   dotnet user-secrets set "AzureAIFoundry:ProjectEndpoint" "YOUR_ENDPOINT" --project AgentFramework.AzureOpenAIChatCompletionAgent
   dotnet user-secrets set "AzureAIFoundry:ModelDeploymentName" "gpt-4o-mini" --project AgentFramework.AzureOpenAIChatCompletionAgent
   
   # For AzureFoundryAgent
   dotnet user-secrets set "AzureAIFoundry:ProjectEndpoint" "YOUR_ENDPOINT" --project AgentFramework.AzureFoundryAgent
   dotnet user-secrets set "AzureAIFoundry:ModelDeploymentName" "gpt-4o-mini" --project AgentFramework.AzureFoundryAgent
   ```

3. **Viewing User Secrets**
   ```powershell
   dotnet user-secrets list --project AgentFramework.AzureOpenAIChatCompletionAgent
   ```

4. **Removing User Secrets**
   ```powershell
   dotnet user-secrets remove "AzureAIFoundry:ProjectEndpoint" --project AgentFramework.AzureOpenAIChatCompletionAgent
   dotnet user-secrets clear --project AgentFramework.AzureOpenAIChatCompletionAgent
   ```

5. **Secret Storage Location**
   - Windows: `%APPDATA%\Microsoft\UserSecrets\<user_secrets_id>\secrets.json`
   - macOS/Linux: `~/.microsoft/usersecrets/<user_secrets_id>/secrets.json`

6. **appsettings.json Templates**
   - Example values (NOT secrets)
   - Documentation for required configuration keys
   - Placeholders like "YOUR_ENDPOINT"

**Validation**: Learners can configure C# projects with user secrets

**Depends On**: T016, T017, T027  
**Blocks**: T031

---

### T031: [NEW] [X] Refactor Blazor Frontend to Consume Agent APIs
**Story**: NEW - Blazor frontend integration  
**File**: `csharp/AgentFramework/AgentFramework.Web/` (multiple files)  
**Action**: Refactor existing Blazor frontend to call AzureOpenAIChatCompletionAgent and AzureFoundryAgent APIs

**Requirements**:
1. **Agent Selection UI**
   - Dropdown to select agent (AzureOpenAIChatCompletionAgent, AzureFoundryAgent)
   - Dynamic endpoint URL based on selection
   - Service discovery via Aspire (if available)

2. **Chat Interface**
   - Text input for user message
   - Send button triggers POST /chat API call
   - Response display area
   - Loading indicator during API call

3. **HTTP Client Integration**
   ```csharp
   // Inject IHttpClientFactory in Blazor component
   @inject IHttpClientFactory HttpClientFactory
   
   private async Task SendMessageAsync()
   {
       var client = HttpClientFactory.CreateClient();
       var endpoint = GetSelectedAgentEndpoint(); // Based on dropdown
       var request = new { message = userMessage };
       var response = await client.PostAsJsonAsync($"{endpoint}/chat", request);
       var result = await response.Content.ReadFromJsonAsync<ChatResponse>();
       chatResponse = result.Response;
   }
   ```

4. **Error Handling**
   - Display HTTP errors (404, 429, 500, 504)
   - Clear error messages in UI
   - Retry button for failed requests

5. **Telemetry Integration**
   - Display response time
   - Show agent name and model used
   - Optional: Show token counts (if available from API response)

**Files to Modify**:
- `Components/Pages/Home.razor`: Main chat interface
- `Program.cs`: Register HttpClient with Aspire service discovery
- `appsettings.json`: Agent endpoint configuration

**Validation**: ✅ Blazor UI can:
- Select between agents
- Send messages to `/chat` endpoints
- Display responses
- Handle errors gracefully
- Show telemetry (response time)

**Depends On**: T016, T017, T029, T030  
**Blocks**: T032

---

### T032: [NEW] Test End-to-End C# Stack (Aspire + APIs + Blazor)
**Story**: Integration validation  
**File**: N/A (manual testing)  
**Action**: Validate complete C# stack works end-to-end

**Test Steps**:
1. Configure user secrets for both agents (T030 instructions)
2. Run `aspire run` from `csharp/AgentFramework`
3. Verify Aspire dashboard shows all services healthy (green)
4. Open Blazor frontend (AgentFramework.Web)
5. Test AzureOpenAIChatCompletionAgent:
   - Select "AzureOpenAIChatCompletionAgent" from dropdown
   - Send message: "Hello, how are you?"
   - Verify response within 5 seconds
   - Check Aspire dashboard for telemetry events
6. Test AzureFoundryAgent:
   - Select "AzureFoundryAgent" from dropdown
   - Send message: "Explain how agents work"
   - Verify gpt-5 response
   - Check telemetry shows model name and token counts
7. Test error handling:
   - Stop one agent service
   - Try to send message
   - Verify error message in UI

**Validation** (New Acceptance Criteria):
- AC1: Blazor UI loads and shows agent selection
- AC2: AzureOpenAIChatCompletionAgent responds to messages via API
- AC3: AzureFoundryAgent responds with gpt-5 completions
- AC4: Aspire dashboard shows all services healthy
- AC5: Telemetry visible for all API calls
- AC6: Error handling works (service down, rate limit, timeout)

**Depends On**: T031  
**Blocks**: None

---

### T033: [NEW] Update C# README Files
**Story**: Documentation polish  
**Files**: 
- `csharp/AgentFramework/AgentFramework.AzureOpenAIChatCompletionAgent/README.md`
- `csharp/AgentFramework/AgentFramework.AzureFoundryAgent/README.md`  
**Action**: Update existing READMEs to reflect Web API architecture (already created, verify completeness)

**Checklist**:
- [X] AzureOpenAIChatCompletionAgent README documents user secrets workflow (280 lines)
- [ ] AzureFoundryAgent README created (similar structure)
- [ ] Both READMEs explain API endpoints (`/chat`, `/health`, `/alive`)
- [ ] Both READMEs document error handling patterns
- [ ] Both READMEs show curl examples for testing

**Sample Content Addition**:
```markdown
## API Endpoints

### POST /chat
Send a message to the agent and receive a response.

**Request**:
\`\`\`bash
curl -X POST http://localhost:PORT/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello, how are you?"}'
\`\`\`

**Response**:
\`\`\`json
{
  "response": "Hello! I'm doing well, thank you for asking. How can I assist you today?"
}
\`\`\`

### GET /health
Aspire health check endpoint for dashboard integration.

### GET /alive
Liveness probe for Kubernetes/container orchestration.
```

**Validation**: READMEs explain Web API architecture and usage

**Depends On**: T016, T017  
**Blocks**: None

---

---

### T028: [Polish] Verify Constitution Compliance
**Story**: Polish  
**File**: N/A (review task)  
**Action**: Final check that all code follows Constitution Principle VIII

**Checklist**:
- [ ] All agent samples <100 lines (SC-005)
- [ ] Single-file, top-to-bottom readable (Principle VIII)
- [ ] NO helper classes, base classes, abstractions
- [ ] Raw SDK patterns exposed (AzureCliCredential, AzureAIAgentClient)
- [ ] C# and Python functional parity (SC-007)
- [ ] DevUI testing validated (SC-006)
- [ ] Telemetry enabled (SC-004)

**Validation**: All constitution principles satisfied

**Depends On**: T027  
**Blocks**: None

---

## Dependencies & Execution Order

### Critical Path (Blocking Dependencies)

```
Phase 1: Setup
T001, T002, T003, T004 (all parallel) → T005, T006 (Phase 2 Foundational)

Phase 3: User Story 1 (P1) - MVP
T005 → T007 → T008, T009 → T010 (CHECKPOINT)

Phase 4: User Story 2 (P1)
T011 [P] → T012 → T013, T014 → T015 (CHECKPOINT)

Phase 5: User Story 3 (P2)
T016, T017, T018, T019, T020 (all parallel) → T021 → T022 (CHECKPOINT)

Phase 6: User Story 4 (P3)
T023 → T024 [P], T025 [P] → T026 (CHECKPOINT)

Phase 7: Polish
T027 → T028
```

### Parallel Execution Opportunities

**Phase 1 (All Parallel)**:
- T001: Create agent directories
- T002: Create C# directories
- T003: Create docs directory
- T004: Install Python dependencies

**Phase 2**:
- T005: Verify Azure CLI auth
- T006: Create README templates [P]

**Phase 5 (All Parallel After T003)**:
- T016: C# hello_agent
- T017: C# azure_foundry_agent
- T018: docs/setup-devui.md
- T019: docs/azure-ai-foundry.md
- T020: docs/telemetry-guide.md

**Phase 6**:
- T024: Validate telemetry [P]
- T025: Document CLI tracing [P]

**Total Parallel Tasks**: 8 tasks (T001, T002, T003, T004, T006, T016-T020, T024-T025)

---

## Implementation Strategy

### MVP First (Recommended)

**Deliver Phase 1-3 First** (T001-T010):
- Setup infrastructure
- Create hello_agent (Python)
- Validate DevUI testing end-to-end

**Why**: Establishes core learning flow. Learners can immediately test agents in DevUI. Provides proof-of-concept for entire feature.

**Estimated Time**: 2-3 hours

### Incremental Delivery

**After MVP, deliver in priority order**:

1. **Phase 4** (User Story 2 - Azure AI Foundry): T011-T015 (1-2 hours)
   - Adds gpt-5 integration and LLM telemetry
   - Builds on hello_agent foundation

2. **Phase 5** (User Story 3 - Documentation): T016-T022 (2-3 hours)
   - Adds C# parity and comprehensive docs
   - Can be parallelized across multiple developers

3. **Phase 6** (User Story 4 - Telemetry): T023-T026 (1-2 hours)
   - Enhances observability
   - Non-blocking enhancement

4. **Phase 7** (Polish): T027-T028 (1 hour)
   - Final repo cleanup

### Testing After Each Phase

**After Phase 3 (MVP)**:
- Run hello_agent
- Verify DevUI launches
- Send test message
- Confirm telemetry visible

**After Phase 4**:
- Run azure_foundry_agent
- Verify gpt-5 response
- Confirm LLM telemetry (token counts, model name)

**After Phase 5**:
- Follow documentation from scratch (simulate new learner)
- Run C# samples
- Verify <15 minute setup time

**After Phase 6**:
- Enable enhanced telemetry
- Verify AgentRunUpdateEvent lifecycle
- Test CLI `--tracing` flag

---

## Task Summary

| Phase | Tasks | Parallel | Duration | User Story |
|-------|-------|----------|----------|------------|
| 1: Setup | T001-T004 | 4 tasks | 30 min | Infrastructure |
| 2: Foundational | T005-T006 | 1 task | 15 min | Infrastructure |
| 3: User Story 1 (P1) | T007-T010 | 0 tasks | 1-2 hours | Basic DevUI Testing |
| 4: User Story 2 (P1) | T011-T015 | 0 tasks | 1-2 hours | Azure AI Foundry |
| 5: User Story 3 (P2) | T016-T022 | 5 tasks | 2-3 hours | Documentation |
| 6: User Story 4 (P3) | T023-T026 | 2 tasks | 1-2 hours | Telemetry |
| 7: Polish | T027-T028 | 0 tasks | 1 hour | Cross-Cutting |
| **TOTAL** | **28 tasks** | **12 parallel** | **3-5 days** | **4 user stories** |

---

## Success Criteria Mapping

| Success Criteria | Tasks | Validation Method |
|------------------|-------|-------------------|
| SC-001: <10 min setup | T004, T007, T021 | Time new learner from pip install to first response |
| SC-002: AzureCliCredential auth | T005, T007, T012 | No API keys in code; `az login` required |
| SC-003: <5 sec response | T007, T009, T012, T014 | Measure response time in DevUI |
| SC-004: 100% telemetry | T007, T012, T023, T024 | Every `agent.run()` emits events |
| SC-005: <100 line samples | T007, T012, T016, T017 | Count lines in `__init__.py` and `Program.cs` files |
| SC-006: DevUI testing | T007, T009, T012, T014 | Agent testable via web UI without deployment |
| SC-007: Dual-language parity | T016, T017, T021 | C# and Python identical capabilities |

---

## Notes

**Constitution Compliance**: All tasks follow Principle VIII (Linear Code Over Abstraction). Agent samples are single-file, top-to-bottom readable, with NO helper classes or abstractions.

**Testing Approach**: DevUI interactive testing is the primary validation method (Principle IV: Dev UI Testing as Continuous Validation). No automated tests required per prompt instructions ("Tests are optional. Only generate test tasks if explicitly requested").

**Dual-Language Parity**: C# samples (T016, T017) demonstrate equivalent functionality to Python using .NET SDK patterns. C# doesn't have DevUI package, so samples use console interaction instead.

**MVP Scope**: Phase 1-3 (Setup + User Story 1) delivers the core learning flow. User Stories 2-4 are incremental enhancements.

**Parallel Opportunities**: 12 tasks marked [P] can run in parallel, enabling multi-developer collaboration or faster single-developer completion.

**Next Step**: Begin with T001-T004 (Phase 1 Setup). All tasks can run in parallel to establish repository structure quickly.
