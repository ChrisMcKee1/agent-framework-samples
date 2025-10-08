# Microsoft Agent Framework Learning Kit

A constitution-driven learning kit for mastering the Microsoft Agent Framework through hands-on, single-file code samples demonstrating agents, tools, memory, workflows, and observability patterns.

## Overview

This repository provides **dual-language parity** (Python + C#) examples for learning the Microsoft Agent Framework SDK, with focus on Azure AI Foundry integration, DevUI testing, and production-ready patterns.

**Key Features**:
- 🎯 **Agent-first development** - Every sample starts with a working agent
- 🔄 **Dual-language parity** - Python and C# implementations with identical capabilities
- 🧪 **DevUI-first testing** - No deployment required for Python agents
- 🏗️ **Aspire orchestration** - Microservices architecture for C# agents
- 📊 **OpenTelemetry observability** - Built-in telemetry for all agents
- 📖 **Linear code samples** - Single-file, top-to-bottom readable (anti-abstraction pattern)

---

## Architecture Overview

This learning kit demonstrates two parallel architectures that achieve the same goal: **testing multiple agents interactively** using platform-appropriate tooling.

### Python: DevUI Multi-Agent Discovery

**Pattern**: CLI discovers agents → DevUI serves unified web interface

```
agents/
├── hello_agent/           # Basic Azure AI Foundry chat agent
│   ├── agent.py          # Implementation with module-level agent
│   ├── __init__.py       # Export: from .agent import agent
│   ├── .env              # Optional: configuration (auto-loaded)
│   └── README.md         # Learning objective
└── azure_foundry_agent/   # Error handling patterns
    ├── agent.py
    ├── __init__.py
    ├── .env
    └── README.md
```

**Launch**:
```bash
# DevUI discovers all agents in ./agents/ and serves at http://localhost:8080
devui ./agents --port 8080 --tracing
```

**Key Concepts**:
- **DevUI CLI** discovers agents in `/agents/` directory automatically
- Each agent is a separate folder with `agent.py` (implementation) + `__init__.py` (export)
- `.env` files are auto-loaded per agent or from parent directory
- Interactive testing via web interface without deployment
- Module-level agent creation enables DevUI discovery

---

### C#: Aspire Orchestration with Microservice APIs

**Pattern**: AppHost orchestrates services → Blazor frontend consumes APIs → Aspire dashboard monitors

```
csharp/AgentFramework/
├── AgentFramework.AppHost/              # Orchestration entry point
│   └── Program.cs                       # Registers all services
├── AgentFramework.Web/                  # Blazor frontend (unified UI)
│   └── Components/Pages/Home.razor     # Consumes agent APIs
├── AgentFramework.AzureOpenAIChatCompletionAgent/  # Web API
│   ├── Program.cs                       # ChatClientAgent + /chat endpoint
│   └── README.md                        # Learning objective
└── AgentFramework.AzureFoundryAgent/    # Web API with error handling
    ├── Program.cs                       # Comprehensive error patterns
    └── README.md                        # Learning objective
```

**Launch**:
```bash
cd csharp/AgentFramework
aspire run  # Dashboard opens at https://localhost:17189
```

**Key Concepts**:
- **AppHost** manages service discovery, health checks, telemetry aggregation
- **Each agent is a separate Web API project** exposing `/chat`, `/health`, `/alive`, `/openapi` endpoints
- **Blazor frontend** provides unified testing interface (analogous to Python's DevUI)
- **Microservices architecture** enables clear learning boundaries (one API = one agent concept)
- **User secrets** per project for secure configuration (not `.env` files)
- **ServiceDefaults** provide shared health checks, OpenTelemetry, service discovery
- **Production-ready**: Web APIs deployable to Azure Container Apps, AKS, App Service

**Parallel to Python**: AppHost orchestrates like `devui` CLI discovers; Blazor aggregates like DevUI web UI

---

## Quick Start

### Prerequisites

**Python**:
- Python 3.9-3.11
- Azure CLI (`az login` completed)
- `pip install agent-framework-devui --pre`

**C#**:
- .NET 9.0 SDK
- Azure CLI (`az login` completed)
- Aspire CLI (`dotnet tool install -g Aspire.Cli`)

### Python: Run Your First Agent

```bash
# Install DevUI
pip install agent-framework-devui --pre azure-identity azure-ai-projects

# Launch all agents
devui ./agents --port 8080 --tracing

# Opens http://localhost:8080 with interactive chat interface
```

### C#: Run Aspire Stack

```bash
# Navigate to solution
cd csharp/AgentFramework

# Configure user secrets for both agents
dotnet user-secrets set "AzureAIFoundry:ProjectEndpoint" "YOUR_ENDPOINT" --project AgentFramework.AzureOpenAIChatCompletionAgent
dotnet user-secrets set "AzureAIFoundry:ModelDeploymentName" "gpt-5" --project AgentFramework.AzureOpenAIChatCompletionAgent

dotnet user-secrets set "AzureAIFoundry:ProjectEndpoint" "YOUR_ENDPOINT" --project AgentFramework.AzureFoundryAgent
dotnet user-secrets set "AzureAIFoundry:ModelDeploymentName" "gpt-5" --project AgentFramework.AzureFoundryAgent

# Launch Aspire dashboard and all services
aspire run

# Opens https://localhost:17189 with Aspire dashboard
# Blazor frontend available via dashboard resources view
```

---

## Agent Samples

### Python (DevUI Interactive Testing)

| Agent | Learning Objective | Key Patterns |
|-------|-------------------|--------------|
| [hello_agent](agents/AzureOpenAIChatCompletionAgent/) | Basic Azure AI Foundry chat agent | AzureCliCredential, programmatic `serve()`, module-level agent |
| [azure_foundry_agent](agents/azure_foundry_agent/) | Comprehensive error handling | Auth failures, network timeouts, model errors, actionable messages |

**Testing**: `devui ./agents --port 8080 --tracing`

### C# (Aspire Web APIs)

| Service | Learning Objective | Key Patterns |
|---------|-------------------|--------------|
| [AzureOpenAIChatCompletionAgent](csharp/AgentFramework/AgentFramework.AzureOpenAIChatCompletionAgent/) | ChatClientAgent + Microsoft.Extensions.AI | Dependency injection, singleton pattern, minimal API |
| [AzureFoundryAgent](csharp/AgentFramework/AgentFramework.AzureFoundryAgent/) | Production error handling | Startup validation, runtime resilience, error categorization (429, 504, 500) |

**Testing**: `cd csharp/AgentFramework; aspire run` → Dashboard at `https://localhost:17189`

---

## Documentation

### Getting Started
- [DevUI Setup Guide](docs/setup-devui.md) - Python agent testing workflow
- [Azure AI Foundry Configuration](docs/azure-ai-foundry.md) - Model endpoints, authentication, configuration patterns
- [Environment Configuration](docs/environment-config.md) - `.env` files, user secrets, best practices

### Architecture Comparisons
- [Microsoft Agent SDKs Comparison](microsoft-agent-sdks-comparison.md) - Strategic analysis of Microsoft's agent SDKs

### Project Governance
- [Constitution](.specify/memory/constitution.md) - 8 non-negotiable principles governing development
- [Spec Kit Workflow](.github/prompts/) - AI-assisted feature planning and implementation

---

## Constitution Principles

This learning kit follows **8 core principles** documented in [constitution.md](.specify/memory/constitution.md):

1. **Agent-First Development** - Every sample starts with a working agent
2. **Dual-Language Parity** - C# and Python achieve functional equivalence
3. **Workflow Orchestration as Composition** - Workflows are explicit agent compositions
4. **Dev UI Testing as Continuous Validation** - DevUI/Aspire testing is mandatory before deployment
5. **Observability and Telemetry** - OpenTelemetry enabled from the start
6. **Persistence and State Management** - Threads, memory, and multi-turn conversations
7. **Experimentation Over Premature Optimization** - Clarity > production patterns in samples
8. **Linear Code Over Abstraction (NON-NEGOTIABLE)** - Single-file, top-to-bottom readable code; NO helper classes or abstractions

**Critical Rule**: Learning samples MUST expose raw SDK patterns without abstraction layers. Master the framework first; apply software engineering principles later in production code.

---

## Key Differences: Python vs C#

| Aspect | Python | C# |
|--------|--------|-----|
| **Testing Interface** | DevUI web UI (port 8080) | Aspire dashboard + Blazor frontend |
| **Discovery Mechanism** | CLI auto-discovers `/agents/` folders | AppHost orchestrates registered services |
| **Agent Structure** | Two files: `agent.py` + `__init__.py` | Single `Program.cs` per Web API project |
| **Configuration** | `.env` files (auto-loaded by DevUI) | User secrets (`dotnet user-secrets set`) |
| **Authentication** | `azure.identity.aio.AzureCliCredential` | `Azure.Identity.AzureCliCredential` |
| **Multi-Agent** | `devui ./agents` discovers all agents | AppHost registers services explicitly |
| **Health Checks** | DevUI built-in | Aspire ServiceDefaults (`/health`, `/alive`) |
| **Deployment** | Azure Functions, Container Apps | Azure Container Apps, AKS, App Service |
| **Telemetry** | Console output + `--tracing` flag | Aspire dashboard + OpenTelemetry |

---

## Project Structure

```
.
├── agents/                    # Python agents (DevUI-discoverable)
│   ├── hello_agent/
│   └── azure_foundry_agent/
├── csharp/AgentFramework/     # C# Aspire solution
│   ├── AgentFramework.AppHost/           # Orchestration
│   ├── AgentFramework.Web/               # Blazor frontend
│   ├── AgentFramework.AzureOpenAIChatCompletionAgent/  # Web API
│   └── AgentFramework.AzureFoundryAgent/ # Web API
├── docs/                      # Learning guides
│   ├── setup-devui.md
│   ├── azure-ai-foundry.md
│   └── environment-config.md
├── specs/                     # Feature specifications (Spec Kit workflow)
│   └── 001-setup-devui-pip/
├── .specify/                  # Governance and automation
│   ├── memory/constitution.md
│   └── templates/
└── .github/                   # AI-assisted workflows
    ├── copilot-instructions.md
    └── prompts/               # Spec Kit prompts
```

---

## Contributing

This repository follows a **constitution-driven workflow**:

1. All features start with a specification in `/specs/`
2. Specifications must pass the **constitution check** (8 principles)
3. Implementation follows the **Spec Kit workflow** (specify → plan → tasks → implement)
4. All agents must be tested in DevUI (Python) or Aspire (C#) before merge
5. Code must follow **Principle VIII** (Linear Code Over Abstraction)

See [constitution.md](.specify/memory/constitution.md) for complete governance rules.

---

## Troubleshooting

### Python: DevUI Issues

**Port already in use**:
```bash
devui ./agents --port 8081  # Use different port
```

**`devui` command not found**:
```bash
python -m agent_framework.devui ./agents --port 8080  # Use module syntax
```

**Azure CLI auth expired**:
```bash
az login  # Re-authenticate
az account show  # Verify session
```

### C#: Aspire Issues

**User secrets not working**:
```bash
cd AgentFramework.AzureOpenAIChatCompletionAgent
dotnet user-secrets list  # Verify secrets are set
```

**Build fails**:
```bash
dotnet restore
dotnet build --configuration Debug
```

**Aspire dashboard not opening**:
```bash
aspire --version  # Verify Aspire CLI installed
dotnet tool update -g Aspire.Cli  # Update to latest
```

---

## Resources

### Official Documentation
- [Microsoft Agent Framework Docs](https://learn.microsoft.com/en-us/agent-framework/)
- [Azure AI Foundry](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [DevUI PyPI Package](https://pypi.org/project/agent-framework-devui/)
- [.NET Aspire](https://learn.microsoft.com/en-us/dotnet/aspire/)

### Related Projects
- [Azure AI Foundry SDK](https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/ai)
- [OpenTelemetry .NET](https://github.com/open-telemetry/opentelemetry-dotnet)
- [OpenTelemetry Python](https://github.com/open-telemetry/opentelemetry-python)

---

## License

[Specify your license here]

---

## Support

**Found an issue?** Open an issue in this repository with:
- Your OS and SDK versions (Python/C#/.NET/Aspire)
- Steps to reproduce
- Expected vs actual behavior
- Relevant logs or error messages

**Questions about Agent Framework?** Refer to [Microsoft Learn documentation](https://learn.microsoft.com/en-us/agent-framework/).
