# Research: Agent Framework DevUI Setup with Azure AI Foundry

**Feature**: 001-setup-devui-pip  
**Date**: 2025-10-07  
**Purpose**: Document research findings, technology decisions, and best practices for implementing DevUI testing with Azure AI Foundry integration

## Research Tasks Completed

### 1. Microsoft Agent Framework SDK Research

**Finding**: The Microsoft Agent Framework supports both Python and C# with functional parity
- **Python Package**: `agent-framework` (primary SDK)
- **C# Package**: `Microsoft.Agents.AI` 
- **Versions**: Python 3.9-3.11, .NET 8.0+
- **Authentication**: Primary pattern uses `AzureCliCredential` from `azure-identity` package

**Decision**: Use official SDK packages with AzureCliCredential for authentication  
**Rationale**: Aligns with user requirement "do not use API key instead use AzureCliCredential" and follows Microsoft Learn best practices

**References**:
- [Agent Framework Python Quickstart](https://learn.microsoft.com/en-us/agent-framework/tutorials/agents/run-agent)
- [Azure AI Foundry Agent Types](https://learn.microsoft.com/en-us/agent-framework/user-guide/agents/agent-types/azure-ai-foundry-agent)

### 2. DevUI / Testing Interface (CORRECTED)

**Finding**: The `agent-framework-devui` package IS the official testing interface for Microsoft Agent Framework
- **Package**: `agent-framework-devui` (PyPI - https://pypi.org/project/agent-framework-devui/)
- **Install**: `pip install agent-framework-devui --pre` (pre-release package)
- **Default Port**: 8080 (NOT 3979 - spec needs correction)
- **Source**: https://github.com/microsoft/agent-framework/tree/main/python/packages/devui
- **Purpose**: "A lightweight, standalone sample app interface for running entities (agents/workflows) in the Microsoft Agent Framework"

**Key Features**:
1. **Programmatic Launch**: `from agent_framework.devui import serve` → `serve(entities=[agent], auto_open=True)`
2. **CLI Launch**: `devui ./agents --port 8080` for directory-based discovery
3. **Built-in Telemetry Viewing**: `--tracing framework|workflow|all` flag to view OpenTelemetry traces
4. **OpenAI-Compatible API**: POST `/v1/responses` endpoint with standard OpenAI format
5. **Sample Gallery**: Displays curated examples from Agent Framework repo when no local entities found

**Decision**: Use `agent-framework-devui` package as specified by user  
**Rationale**: 
- This IS the official Microsoft Agent Framework DevUI (part of the main repository)
- User explicitly provided the PyPI link and GitHub source
- Marked as "sample app" for getting started (aligns with Principle VII: Experimentation)
- Native integration with Agent Framework SDK
- Built-in telemetry viewing (aligns with Principle V: Observability)

**Port Correction**: Spec incorrectly states port 3979 (likely confused with Teams App Test Tool). DevUI **default is port 8080**. This needs correction in spec.md.

**Two Usage Patterns**:
1. **Programmatic** (simpler for learning, aligns with Principle VIII):
```python
from agent_framework.devui import serve
serve(entities=[agent], auto_open=True)  # Opens http://localhost:8080
```

2. **CLI-based** (requires directory structure with `__init__.py` exports):
```bash
devui ./agents --port 8080 --tracing framework
```

**References**:
- [DevUI GitHub](https://github.com/microsoft/agent-framework/tree/main/python/packages/devui)
- [DevUI README](https://github.com/microsoft/agent-framework/blob/main/python/packages/devui/README.md)
- [DevUI PyPI](https://pypi.org/project/agent-framework-devui/)

### 3. Azure AI Foundry Agent Integration

**Finding**: Azure AI Foundry provides hosted agent services with two integration patterns:
- **Pattern A**: Use `AzureAIAgentClient` with project endpoint (format: `https://project.services.ai.azure.com/api/projects/project-id`)
- **Pattern B**: Use `AIProjectClient` from `azure-ai-projects` package for persistent agent management

**Decision**: Use **Pattern A** (`AzureAIAgentClient`) for learning samples  
**Rationale**:
- Simpler, fewer lines of code (aligns with Principle VIII: Linear Code Over Abstraction)
- Matches user's provided endpoint format: `https://agents-foundry.services.ai.azure.com/api/projects/agents-project`
- Single-file sample constraint (under 100 lines per SC-005)
- Pattern B adds agent lifecycle management complexity not needed for "Hello World" samples

**Sample Code Pattern** (from Microsoft Learn):
```python
from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential

async with AzureCliCredential() as credential:
    agent = AzureAIAgentClient(
        project_endpoint="https://project.services.ai.azure.com/api/projects/project-id",
        model_deployment_name="gpt-4o-mini",
        async_credential=credential
    ).create_agent(
        instructions="You are a helpful assistant.",
        name="HelperAgent"
    )
    result = await agent.run("Hello!")
    print(result.text)
```

**References**:
- [Azure AI Foundry Agent Code Samples](https://learn.microsoft.com/en-us/agent-framework/user-guide/agents/agent-types/azure-ai-foundry-agent)

### 4. C# Implementation Architecture: Web APIs + Aspire + Blazor (NEW DECISION)

**Context**: Original plan specified console applications for C# (tasks T016-T017). During implementation, pivoted to Web API architecture for better frontend integration.

**Finding**: C# agent samples implemented as ASP.NET Core Web APIs orchestrated by .NET Aspire 9.5:

**Architecture Components**:
1. **Agent Web APIs**: Each agent (AzureOpenAIChatCompletionAgent, AzureFoundryAgent) is a separate Web API service
   - Minimal API pattern with `/chat` endpoint
   - Health checks at `/health` and `/alive` for Aspire integration
   - OpenAPI specification at `/openapi` (development only)

2. **Dependency Injection with Singleton Pattern**:
   - `PersistentAgentsClient` registered as singleton (created once, reused for app lifetime)
   - `AIAgent` registered as singleton (created at startup, not per-request)
   - Agents injected into minimal API endpoints via constructor injection
   - **Performance benefit**: No per-request agent creation overhead

3. **Aspire Orchestration**:
   - AppHost project orchestrates all services
   - ServiceDefaults provide health checks, OpenTelemetry, service discovery
   - Dashboard at `https://localhost:17189` for monitoring
   - Health check dependencies: services wait for dependencies to be healthy

4. **Configuration Management**:
   - **User secrets** for sensitive configuration (NOT .env files - .NET best practice)
   - `appsettings.json` for templates/examples only (never commit secrets)
   - Configuration validation at startup with clear error messages
   - Example commands:
     ```powershell
     dotnet user-secrets set "AzureAIFoundry:ProjectEndpoint" "YOUR_ENDPOINT" --project AgentFramework.AzureOpenAIChatCompletionAgent
     dotnet user-secrets set "AzureAIFoundry:ModelDeploymentName" "gpt-4o-mini" --project AgentFramework.AzureOpenAIChatCompletionAgent
     ```

5. **Blazor Frontend** (AgentFramework.Web):
   - Consumes agent APIs via HttpClient
   - Agent selection UI (dropdown for AzureOpenAIChatCompletionAgent, AzureFoundryAgent)
   - Chat interface with message input/response display
   - Error handling for HTTP errors (404, 429, 500, 504)
   - Telemetry display (response time, agent name, model used)

**Decision**: Use **Web API + Aspire + Blazor architecture** for C# samples instead of console applications

**Rationale**:
1. **Frontend Integration**: Web APIs enable Blazor UI to consume agent services (user requirement: "wire up to our web front end application")
2. **Production-Ready Patterns**: Demonstrates real-world architecture (RESTful APIs, health checks, observability)
3. **C# Idioms**: Proper dependency injection, singleton lifecycle, minimal API pattern
4. **Aspire Benefits**: Built-in health checks, OpenTelemetry, service discovery, dashboard visualization
5. **Dual-Language Parity**: Both Python (DevUI) and C# (Blazor) have interactive testing interfaces
6. **Testability**: HTTP endpoints testable via curl, Postman, Blazor UI, or automated tests
7. **Constitution Compliance**:
   - **Principle VIII**: Single Program.cs file, 89-133 lines, no abstractions
   - **Principle II**: C# achieves same capabilities as Python (agent creation, Azure AI Foundry integration)
   - **Principle IV**: Blazor UI provides equivalent interactive testing to Python DevUI
   - **Principle V**: OpenTelemetry built-in via Aspire ServiceDefaults

**Implementation Details**:
- **AzureOpenAIChatCompletionAgent**: 89 lines, basic agent with dependency injection
- **AzureFoundryAgent**: 133 lines, comprehensive error handling (auth failures, model not found, rate limiting)
- **Build Status**: ✅ Succeeded (verified 2025-10-08)
- **Aspire Dashboard**: ✅ Running at https://localhost:17189

**Sample Code Structure**:
```csharp
// Program.cs - Single file, top-to-bottom readable
using Azure.AI.Agents.Persistent;
using Azure.Identity;
using Microsoft.Agents.AI;

var builder = WebApplication.CreateBuilder(args);
builder.AddServiceDefaults(); // Aspire integration

// Register PersistentAgentsClient as singleton
builder.Services.AddSingleton<PersistentAgentsClient>(sp => { /* config */ });

// Register AIAgent as singleton (created once at startup)
builder.Services.AddSingleton<AIAgent>(sp => { /* creation logic */ });

var app = builder.Build();
app.MapDefaultEndpoints(); // /health, /alive

// POST /chat endpoint - agent injected from DI
app.MapPost("/chat", async (ChatRequest request, AIAgent agent) =>
{
    var response = await agent.RunAsync(request.Message);
    return Results.Ok(new ChatResponse { Response = response.Text });
});

app.Run();

record ChatRequest(string Message);
record ChatResponse { public string Response { get; init; } = string.Empty; }
```

**API Usage Examples**:
```powershell
# Test AzureOpenAIChatCompletionAgent endpoint
curl -X POST http://localhost:PORT/chat -H "Content-Type: application/json" -d '{"message":"Hello"}'

# Check health status
curl http://localhost:PORT/health

# Run full stack
cd csharp/AgentFramework
aspire run
```

**Impact on Tasks**:
- T016: Marked complete with Web API implementation (not console app)
- T017: Marked complete with Web API implementation (not console app)
- T029-T033: NEW tasks added for documentation and Blazor integration

**References**:
- [.NET Aspire 9.5 Documentation](https://learn.microsoft.com/en-us/dotnet/aspire/)
- [ASP.NET Core Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis)
- [.NET User Secrets](https://learn.microsoft.com/en-us/aspnet/core/security/app-secrets)
- [Agent Framework C# Samples](https://learn.microsoft.com/en-us/agent-framework/user-guide/agents/agent-types/azure-ai-foundry-agent?pivots=programming-language-csharp)

---### 4. OpenTelemetry Observability Integration

**Finding**: Agent Framework has built-in OpenTelemetry support with two setup methods:
- **Method A**: Call `setup_observability()` from `agent_framework.observability`
- **Method B**: Set environment variable `ENABLE_OTEL=true`
- **Azure AI Foundry Enhancement**: `setup_azure_ai_observability()` automatically configures Application Insights

**Decision**: Use Method A (`setup_observability()`) explicitly in sample code  
**Rationale**:
- Principle VIII requires explicit, visible patterns (not hidden in environment variables)
- Single-file sample shows the observability setup inline
- Learners see the telemetry configuration as part of the linear code flow

**Sample Pattern**:
```python
from agent_framework.observability import setup_observability

# Enable observability at the start
setup_observability(enable_sensitive_data=True)  # Shows LLM prompts/responses in logs
```

**Telemetry Events Captured**:
- `invoke_agent <agent_name>`: Top-level agent invocation
- `chat <model_name>`: LLM calls with token usage
- `gen_ai.client.operation.duration`: Histogram of operation timing
- `gen_ai.client.token.usage`: Token consumption metrics

**References**:
- [Agent Observability Tutorial](https://learn.microsoft.com/en-us/agent-framework/tutorials/agents/enable-observability)
- [Workflow Observability](https://learn.microsoft.com/en-us/agent-framework/user-guide/workflows/observability)

### 5. Async/Await Pattern Requirements

**Finding**: Python Agent Framework uses async/await extensively
- All agent operations (`run()`, `run_streaming()`) are async
- Azure credential providers have async variants (`azure.identity.aio`)
- Context managers (`async with`) are the recommended pattern

**Decision**: Use async/await with `asyncio.run(main())` wrapper pattern  
**Rationale**:
- Required by SDK (not optional)
- Aligns with Microsoft Learn sample code patterns
- Single `main()` function keeps code linear (Principle VIII)

**Sample Pattern**:
```python
import asyncio

async def main():
    # All agent code here
    async with AzureCliCredential() as credential:
        agent = AzureAIAgentClient(async_credential=credential).create_agent(...)
        result = await agent.run("Hello")
        print(result.text)

if __name__ == "__main__":
    asyncio.run(main())
```

### 6. C# Implementation Parity Research

**Finding**: C# Agent Framework uses similar patterns with synchronous variants
- **Package**: `Microsoft.Agents.AI`
- **Auth**: `Azure.Identity` package with `AzureCliCredential` (synchronous by default)
- **Pattern**: Uses `await` with `Task<T>` return types

**Decision**: Mirror Python async pattern in C# using `async Task Main()`  
**Rationale**:
- Principle II (Dual-Language Parity) requires identical capabilities
- Modern C# (C# 7.1+) supports async Main methods
- Keeps code structure aligned between languages

**Sample C# Pattern**:
```csharp
using Microsoft.Agents.AI;
using Azure.Identity;

public class Program
{
    public static async Task Main(string[] args)
    {
        var credential = new AzureCliCredential();
        var agent = new AzureAIAgentClient(credential)
            .CreateAgent("You are helpful.", "HelperAgent");
        var result = await agent.RunAsync("Hello");
        Console.WriteLine(result.Text);
    }
}
```

**References**:
- [C# Agent Framework Quickstart](https://learn.microsoft.com/en-us/agent-framework/tutorials/agents/run-agent?pivots=programming-language-csharp)

## Technology Stack Summary

### Python Implementation
| Component | Package | Version | Purpose |
|-----------|---------|---------|---------|
| Agent Framework | `agent-framework` | Latest | Core SDK |
| DevUI | `agent-framework-devui` | Latest (--pre) | Testing interface (port 8080) |
| Azure Identity | `azure-identity` | Latest | AzureCliCredential authentication |
| Azure AI Projects | `azure-ai-projects` | Latest (optional) | Advanced agent management |
| OpenTelemetry | `opentelemetry-api` | Bundled with agent-framework | Telemetry capture |

### C# Implementation
| Component | Package | Version | Purpose |
|-----------|---------|---------|---------|
| Agent Framework | `Microsoft.Agents.AI` | Latest | Core SDK |
| Azure Identity | `Azure.Identity` | Latest | AzureCliCredential authentication |
| Azure AI OpenAI | `Azure.AI.OpenAI` | Latest | Azure OpenAI integration |
| OpenTelemetry | `OpenTelemetry.Api` | Bundled | Telemetry capture |

## Best Practices Identified

### 1. Credential Management
- **DO**: Use `AzureCliCredential` with `async with` context manager in Python
- **DO**: Assume `az login` is already completed (per spec Assumptions section)
- **DON'T**: Store API keys in code or configuration files
- **DON'T**: Use API key authentication (explicitly excluded per FR-003)

### 2. Error Handling
- **DO**: Provide clear error messages for authentication failures (per Edge Cases in spec)
- **DO**: Distinguish network errors from authentication errors
- **DO**: Include retry guidance in error messages ("Run 'az login' first")
- **DON'T**: Swallow exceptions silently

### 3. Code Structure (Principle VIII Compliance)
- **DO**: Keep all code in a single Python file under 100 lines (SC-005)
- **DO**: Flow linearly: imports → observability setup → agent creation → run → output
- **DO**: Use inline comments to explain each configuration parameter
- **DON'T**: Create helper functions, base classes, or abstractions
- **DON'T**: Split code across multiple modules

### 4. Telemetry
- **DO**: Call `setup_observability()` at the start of the sample
- **DO**: Enable `enable_sensitive_data=True` for learning (shows prompts/responses)
- **DO**: Print telemetry output to console for visibility
- **DON'T**: Hide telemetry behind configuration files

### 5. Documentation
- **DO**: Link to PyPI packages in README files
- **DO**: Explain each configuration parameter inline
- **DO**: Provide exact terminal commands to run samples
- **DON'T**: Assume prior knowledge of Agent Framework patterns

## Decisions Log

| Decision | Rationale | Alternative Considered | Constitutional Alignment |
|----------|-----------|----------------------|-------------------------|
| Use `agent-framework-devui` (PyPI) as official testing interface | Official Microsoft Agent Framework DevUI package, native integration, built-in telemetry viewing | Wait for Microsoft Learn docs to update | Principle VII: Experimentation Over Premature Optimization |
| Use port 8080 (DevUI default) not 3979 | DevUI documentation specifies 8080 as default, 3979 is for Teams App Test Tool | Use port 3979 as originally specified | Following official package documentation |
| Use programmatic `serve()` pattern over CLI discovery | Simpler, single-file sample (aligns with Principle VIII), fewer setup steps | CLI-based `devui ./agents` requiring directory structure | Principle VIII: Linear Code Over Abstraction |
| Use AzureAIAgentClient (Pattern A) over AIProjectClient (Pattern B) | Simpler, fewer lines, matches user endpoint format | AIProjectClient for persistent agents | Principle VIII: Linear Code Over Abstraction |
| Explicit `setup_observability()` call in code | Visible telemetry setup, not hidden in env vars | Environment variable ENABLE_OTEL=true | Principle VIII: Linear Code Over Abstraction |
| Single-file samples under 100 lines | Constitutional requirement SC-005, enables linear reading | Multi-file modular structure | Principle VIII: Linear Code Over Abstraction (NON-NEGOTIABLE) |
| Hardcoded endpoint/model in sample | Principle VII: hardcoded configs initially | External configuration files | Principle VII: Experimentation Over Premature Optimization |

## Open Questions for Implementation

1. **Port Configuration Update**: Spec.md states port 3979 (FR-005) but DevUI default is 8080. Need to update spec or configure DevUI to use 3979 via `--port 3979` flag.
2. **Model Availability**: Verify "gpt-5" model exists in user's Azure AI Foundry project (per spec: "Model name is gpt-5"). If not, adjust to available model (gpt-4o, gpt-4, etc.)
3. **C# DevUI Equivalent**: Determine if C# has equivalent DevUI package or if samples should use different testing approach for Principle II compliance

## Next Phase Artifacts

**Phase 1 will generate**:
- `data-model.md`: Minimal entities (Agent, DevUI Configuration, Telemetry Event)
- `quickstart.md`: 10-minute setup guide with exact commands
- `contracts/`: N/A (no API contracts for learning samples)

**Phase 2 will generate**:
- `tasks.md`: Actionable implementation tasks via `/speckit.tasks` command
