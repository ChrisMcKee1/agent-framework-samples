# GitHub Copilot Instructions: Microsoft Agent Framework Learning Kit

## Project Overview

**What This Is**: A constitution-driven learning kit for mastering the Microsoft Agent Framework through hands-on, single-file code samples demonstrating agents, tools, memory, workflows, and observability patterns.

**Audience**: Developers learning Microsoft Agent Framework SDK (Python + C#) with focus on Azure AI Foundry integration, DevUI testing, and production-ready patterns.

**Key Features**:
- Dual-language parity (Python + C# samples with identical capabilities)
- Constitution-driven development (8 non-negotiable principles)
- Spec Kit workflow for feature planning and implementation
- DevUI-first testing (no deployment required)
- OpenTelemetry observability built-in
- Linear, single-file code samples (anti-abstraction pattern for learning)

**Repository Type**: Learning kit with dual-language (C#/Python) parity  
**Primary Framework**: Microsoft Agent Framework (preview) + .NET Aspire 9.5  
**Governance**: Spec Kit workflow via `.specify/memory/constitution.md` v2.0.1

---

## Tech Stack & Versions

**Languages**: Python 3.9-3.11, C# (.NET 9.0+)  
**Frameworks**: Microsoft Agent Framework (preview), .NET Aspire 9.5  
**Python Packages**: `agent-framework-devui` (DevUI), `azure-identity`, `azure-ai-projects`, `opentelemetry-api`  
**C# Packages**: `Microsoft.Agents.AI`, `Azure.AI.OpenAI`, `Azure.Identity`  
**Testing**: Python: `agent-framework-devui` (pip) | C#: Bot Framework Emulator (temporary) | Optional: Microsoft 365 Agents Playground  
**Linting/Formatting**: pylint, black (Python), dotnet format (C#)  
**Key Services**: Azure AI Foundry (model hosting), Azure CLI (authentication)  
**Observability**: OpenTelemetry (OTLP), Application Insights (optional)

---

## Environment Setup

**Prerequisites Checklist**:

1. **Azure CLI**: Install and authenticate
   ```powershell
   # Install: https://aka.ms/azure-cli
   az login
   az account show  # Verify authentication
   ```

2. **Python Environment** (3.9-3.11)
   ```powershell
   python --version  # Verify 3.9-3.11
   pip install agent-framework-devui --pre
   pip install azure-identity azure-ai-projects opentelemetry-api
   ```

3. **.NET SDK** (9.0+) - for C# samples
   ```powershell
   dotnet --version  # Verify 9.0+
   ```

4. **Optional: .NET Aspire CLI**
   ```powershell
   dotnet tool install -g aspire
   aspire --version
   ```

5. **Verify Prerequisites**
   ```powershell
   .\.specify\scripts\powershell\check-prerequisites.ps1
   ```

---

## Repository Structure Explained

```
.specify/
├── memory/constitution.md          # 8 principles governing all development
├── templates/                      # Spec, plan, tasks, checklist templates
│   ├── spec-template.md           # User story template (P1/P2/P3 priorities)
│   ├── plan-template.md           # Implementation plan with constitution gates
│   ├── tasks-template.md          # Task list organized by user story
│   └── agent-file-template.md     # Agent code template
└── scripts/powershell/            # Automation scripts
    ├── create-new-feature.ps1     # Creates feature branch + spec structure
    ├── check-prerequisites.ps1    # Validates environment setup
    └── common.ps1                 # Shared utilities

.github/
├── copilot-instructions.md        # This file
├── prompts/                       # AI agent prompts for Spec Kit workflow
│   ├── speckit.specify.prompt.md  # Generates spec.md from user description
│   ├── speckit.plan.prompt.md     # Generates plan.md with constitution check
│   ├── speckit.tasks.prompt.md    # Generates tasks.md from plan
│   └── speckit.implement.prompt.md # Guides implementation phase
└── chatmodes/                     # VS Code chat modes
    └── AgentFramework Agent.chatmode.md  # Aspire + Agent Framework mode

specs/###-feature-name/            # Feature specifications (numbered)
├── spec.md                        # User stories, acceptance criteria
├── plan.md                        # Implementation plan, constitution check
├── research.md                    # Technology decisions, findings
├── tasks.md                       # Actionable task list
└── checklists/requirements.md     # Verification checklist

samples/                           # Concept-based learning samples
├── python/                        # Python implementations (snake_case naming)
│   ├── azure_ai_content_understanding/   # Example: Azure AI Content Understanding concept
│   │   ├── main.py               # Single-file implementation
│   │   ├── .env.template         # Required environment variables
│   │   └── README.md             # Learning objective and concept explanation
│   └── [future_concept]/         # Each subdirectory = one concept to teach
└── csharp/                        # C# implementations (PascalCase naming)
    ├── AzureAIContentUnderstanding/      # Mirrors python/azure_ai_content_understanding
    │   ├── Program.cs            # Single-file implementation
    │   ├── AzureAIContentUnderstanding.csproj  # Project file
    │   ├── appsettings.template.json     # Configuration template
    │   └── README.md             # Learning objective and concept explanation
    └── [FutureConcept]/          # Each subdirectory = one concept to teach
```

---

## Build, Test, Run, Debug

### Python Samples

**Run a concept sample**:
```powershell
# Navigate to a concept directory and run
cd samples\python\azure_ai_content_understanding
python main.py  # Runs the sample demonstrating the concept
```

**Run tests** (if provided in concept directory):
```powershell
pytest samples/python/ -v                    # All Python samples
pytest samples/python/azure_ai_content_understanding/ -v      # Specific concept
```

**Lint and format**:
```powershell
pylint samples/python/           # Lint check
black samples/python/ --check    # Format check
black samples/python/            # Auto-format
```

### C# Samples (When Implemented)

**Build**:
```powershell
dotnet build
dotnet build --configuration Release
```

**Run tests**:
```powershell
dotnet test                         # All tests
dotnet test --filter "Category=Agent"  # Filtered tests
```

**Lint and format**:
```powershell
dotnet format --verify-no-changes   # Format check
dotnet format                       # Auto-format
```

**Run concept sample**:
```powershell
# Navigate to a concept directory and run
cd samples\csharp\AzureAIContentUnderstanding
dotnet run
```

### Debug in VS Code

**Python**:
- Set breakpoints in `.py` files
- Use "Python: Current File" launch configuration
- DevUI will launch and pause at breakpoints

**C#**:
- Set breakpoints in `.cs` files
- Use "Launch" or "Attach to Process" configurations
- F5 to start debugging

---

## Local Validation Checklist

Before committing or opening a PR, verify:

**1. Constitution Compliance**
```powershell
# Manual check against .specify/memory/constitution.md
# Key: Principle VIII - NO helper classes, base classes, or abstractions
# Code must be single-file, top-to-bottom readable
```

**2. Code Quality**
```powershell
# Python
black samples/python/ --check
pylint samples/python/

# C#
dotnet format --verify-no-changes
dotnet build /warnaserror
```

**3. Tests Pass**
```powershell
# Python
pytest tests/ -v

# C#
dotnet test
```

**4. Sample Testing**
```powershell
# Run the sample directly (each concept is self-contained)
cd samples\python\azure_ai_content_understanding
python main.py

# Verify:
# - Sample executes successfully
# - Telemetry events visible in console (if applicable)
# - No authentication errors
# - Expected output demonstrates the concept
```

**5. Documentation**
- [ ] `README.md` in concept folder clearly states the learning objective
- [ ] Code has inline comments explaining SDK patterns (not abstractions)
- [ ] `spec.md` acceptance criteria met (if implementing from spec)

**6. Telemetry**
```powershell
# Verify OpenTelemetry events are emitted
# Check console output for:
# - AgentRunUpdateEvent
# - LLM token counts (prompt, completion, total)
# - Model name (e.g., gpt-5)
# - Request duration
```

---

## Architecture & Core Principles

This repository implements a **constitution-driven learning kit** for mastering the Microsoft Agent Framework. All work MUST comply with **8 non-negotiable principles** from `.specify/memory/constitution.md`:

1. **Agent-First Development**: Every sample starts with a working agent before adding complexity
2. **Dual-Language Parity**: C# and Python MUST achieve functional parity (both `/csharp/` and `/python/` folders)
3. **Workflow Orchestration as Composition**: Workflows = explicit agent compositions (sequential → fan-out → conditional)
4. **Dev UI Testing as Continuous Validation**: All agents MUST be testable locally before deployment (Python: `agent-framework-devui`, C#: Bot Framework Emulator)
5. **Observability and Telemetry**: OpenTelemetry enabled from start; LLM/GenAI events captured
6. **Persistence and State Management**: Threads, memory, and multi-turn conversations demonstrated for all agent types
7. **Experimentation Over Premature Optimization**: Clarity > production patterns; hardcoded configs initially
8. **Linear Code Over Abstraction (NON-NEGOTIABLE)**: Single-file, top-to-bottom readable samples; NO **custom** helper classes, builders, or abstractions (SDK classes like ChatClientAgent, WorkflowBuilder are REQUIRED)

**Critical Rule for Copilot**: When generating code, **never** create **custom** abstraction layers (base classes, helper classes, managers, coordinators). Using framework-provided SDK classes (ChatClientAgent, WorkflowBuilder, ChatOptions, etc.) is **required**. Samples must show raw SDK usage, not wrap the SDK in additional layers. Master the framework first; apply software engineering principles later.

### Repository Structure

```
.specify/memory/constitution.md     # Governance document (VERSION 2.0.1)
.specify/templates/                 # Spec, plan, tasks templates
.specify/scripts/powershell/        # Automation scripts
specs/###-feature-name/            # Feature specifications
  ├── spec.md                      # User stories, requirements, success criteria
  ├── plan.md                      # Implementation plan, constitution check
  ├── research.md                  # Technology decisions, findings
  ├── tasks.md                     # Actionable task list
  └── checklists/requirements.md   # Verification checklist
```

---

## Quick Start

**Prerequisites**: Python 3.9-3.11, .NET 8.0+, Azure CLI (`az login` completed)

### Run Current Feature (001-setup-devui-pip)

```powershell
# Create feature workspace
.\.specify\scripts\powershell\create-new-feature.ps1 "Setup DevUI pip integration"

# Install Python dependencies (example)
pip install azure-identity azure-ai-projects opentelemetry-api

# Run a concept sample
cd samples\python\azure_ai_content_understanding
python main.py
```

### Verify Constitution Compliance

```powershell
# Check prerequisites (Spec Kit flow)
.\.specify\scripts\powershell\check-prerequisites.ps1

# Create a new feature specification
.\.specify\scripts\powershell\create-new-feature.ps1 "Your feature description"
```

---

## Critical Workflows

### 1. Spec Kit Flow (Constitution-Driven)

**Sequence**: `constitution → spec → plan → tasks → implement`

```powershell
# 1. Create feature branch and spec structure
.\.specify\scripts\powershell\create-new-feature.ps1 "Feature description"

# 2. Generate specification (via AI agent)
# Populates specs/###-feature-name/spec.md with user stories (P1/P2/P3)

# 3. Generate implementation plan
# Populates specs/###-feature-name/plan.md with constitution checks

# 4. Generate tasks
# Populates specs/###-feature-name/tasks.md organized by user story

# 5. Implement (see next section)

# 6. Validate with checklist
# Review specs/###-feature-name/checklists/requirements.md
```

**Key Files**:
- `.specify/templates/spec-template.md`: User story template (prioritized, independently testable)
- `.specify/templates/plan-template.md`: Implementation plan with constitution gates
- `.specify/templates/tasks-template.md`: Task list organized by user story

### 2. Concept Sample Development (Python Example)

**Single-File Concept Pattern (RECOMMENDED)**

Each concept demonstrates ONE specific SDK feature or pattern:

```
samples/python/azure_ai_content_understanding/
├── main.py              # Single-file implementation demonstrating the concept
├── .env.template        # Required environment variables (user copies to .env)
└── README.md            # Learning objective and concept explanation
```

**Implementation File (`main.py`)**:
```python
"""
Concept: Azure AI Content Understanding
Learning Objective: Demonstrate how to use Azure AI Content Understanding
with the Microsoft Agent Framework to analyze and extract insights from content.
"""
import os
from azure.identity import AzureCliCredential
# ... other imports

# Validate environment variables (NO fallbacks)
endpoint = os.getenv("AZURE_ENDPOINT")
if not endpoint:
    raise ValueError(
        "❌ AZURE_ENDPOINT environment variable not set.\n"
        "💡 Solution: Copy .env.template to .env and configure your endpoint."
    )

# Single-file implementation showing raw SDK usage
# All code in this one file, top-to-bottom readable
# NO helper classes or abstractions (Principle VIII)

def main():
    """Demonstrates Azure AI Content Understanding concept"""
    # Implementation here...
    pass

if __name__ == "__main__":
    main()
```

**README.md Structure**:
```markdown
# Azure AI Content Understanding

## Learning Objective
Learn how to use Azure AI Content Understanding with Microsoft Agent Framework.

## What You'll Learn
- How to configure Azure AI Content Understanding
- How to process content with the SDK
- How to extract insights from the results

## Prerequisites
- Azure CLI authenticated (`az login`)
- Python 3.9-3.11
- Azure AI services deployed

## Setup
1. Copy `.env.template` to `.env`
2. Configure your Azure endpoint and credentials
3. Run: `python main.py`
```

**Critical Requirements**:
1. **Single-file pattern**: All code in `main.py` (no helper modules)
2. **One concept per directory**: Each sample teaches ONE specific feature
3. **Environment validation**: NO fallback values; explicit error messages
4. **README.md**: Clear learning objective stated upfront

### 3. Aspire Integration (Optional)

When integrating with .NET Aspire 9.5:

```powershell
# Create Aspire app
aspire new

# Add integrations
aspire add redis
aspire add postgres

# Run full stack
aspire run

# Update packages
aspire update
```

**Health Check**: All services green in Aspire dashboard at `http://localhost:18888`

---

## House Conventions

### Configuration Best Practices

**CRITICAL SECURITY RULE**: Never use fallback values for environment variables in code.

**Why**: Fallback values in code can lead to accidentally committing sensitive configuration (endpoints, model names, project IDs) to public repositories. This violates security best practices and can expose sensitive information.

**Required Pattern** (Python):
```python
import os

# ❌ WRONG - Never do this
endpoint = os.getenv("AZURE_ENDPOINT", "https://default-endpoint.com")

# ✅ CORRECT - Always validate without fallbacks
endpoint = os.getenv("AZURE_ENDPOINT")
if not endpoint:
    raise ValueError(
        "❌ AZURE_ENDPOINT environment variable not set.\n"
        "💡 Solution: Copy .env.template to .env and configure your endpoint."
    )
```

**Required Pattern** (C#):
```csharp
// ❌ WRONG - Never do this
var endpoint = Environment.GetEnvironmentVariable("AZURE_ENDPOINT") ?? "https://default-endpoint.com";

// ✅ CORRECT - Always validate without fallbacks
var endpoint = Environment.GetEnvironmentVariable("AZURE_ENDPOINT");
if (string.IsNullOrEmpty(endpoint))
{
    throw new InvalidOperationException(
        "❌ AZURE_ENDPOINT environment variable not set.\n" +
        "💡 Solution: Copy .env.template to .env and configure your endpoint."
    );
}
```

**Template Files**:
- Every agent/workflow directory MUST have a `.env.template` file
- The template file shows users exactly what environment variables are required
- Users copy `.env.template` to `.env` and fill in their actual values
- `.env` files are in `.gitignore` and never committed

**Error Messages**:
- Must clearly state which environment variable is missing
- Must point users to the `.env.template` file
- Must provide actionable solutions

### Naming & Layout

- **Python Concepts**: `samples/python/<concept_name>/` (snake_case)
- **C# Concepts**: `samples/csharp/<ConceptName>/` (PascalCase)
- **Specs**: `specs/###-feature-name/` (kebab-case with 3-digit prefix)
- **Language Parity**: Each concept directory in `/python/` has a matching directory in `/csharp/`
- **Concept Structure**: Each concept directory is self-contained with all files needed to demonstrate ONE specific SDK feature or pattern

### Error Handling

- **Azure CLI Auth Failures**: Return clear message: "Azure CLI session expired. Run `az login`"
- **Network Timeouts**: 30-second timeout with distinction between auth/network errors
- **Telemetry**: All errors emit structured OpenTelemetry events
- **Environment Variables**: NEVER use fallback values in code. Always validate required environment variables are set and provide actionable error messages directing users to `.env.template` files

### Testing Style

- **Dev UI First**: Every agent testable in DevUI before production deployment
- **Contract Tests**: pytest (Python), xUnit (C#) for SDK contract validation
- **Independent User Stories**: Each user story (P1, P2, P3) testable independently

### Observability

- **OpenTelemetry**: `.UseOpenTelemetry()` on all agents
- **LLM Telemetry**: Capture token counts, model name, request duration
- **Console Output**: Structured logs with timestamps, event types

---

## Integration Points

### Azure AI Foundry

- **Endpoint Format**: `https://<project>.services.ai.azure.com/api/projects/<project-id>`
- **Authentication**: `AzureCliCredential` (NO API keys in learning samples)
- **Model**: User-specified (e.g., `gpt-5`, `gpt-4o-mini`)

### DevUI (agent-framework-devui)

- **Package**: `pip install agent-framework-devui --pre`
- **Default Port**: `8080` (NOT 3979)
- **Programmatic**: `from agent_framework.devui import serve`
- **CLI**: `devui ./agents --port 8080 --tracing framework`

### Configuration

- **Python**: `.env` files (auto-loaded by DevUI)
- **C#**: `appsettings.json` or `IConfiguration`
- **Secrets**: Azure Key Vault or `dotnet user-secrets` (NEVER commit keys)
- **CRITICAL RULE**: NEVER use fallback values in `os.getenv()` or similar. Always validate environment variables are set and provide clear error messages pointing to `.env.template` files. This prevents accidentally committing sensitive configuration to public repositories.

---

## Spec Kit Workflow (Constitution-Driven)

### Phase 0: Specification

1. Run `.specify/scripts/powershell/create-new-feature.ps1 "Feature description"`
2. Review generated `specs/###-feature-name/spec.md`
3. Validate user stories are **prioritized** (P1/P2/P3) and **independently testable**

### Phase 1: Planning

1. Review `specs/###-feature-name/plan.md`
2. **GATE**: Constitution check MUST pass (8 principles validated)
3. Document assumptions, technical context, and dependencies

### Phase 2: Research

1. Populate `specs/###-feature-name/research.md` with technology decisions
2. Document **why** choices were made (rationale > implementation)

### Phase 3: Implementation

1. Generate `specs/###-feature-name/tasks.md` (organized by user story)
2. Implement each task following **Principle VIII** (linear code, no abstraction)
3. Test in DevUI after each agent/workflow completion

### Phase 4: Validation

1. Review `specs/###-feature-name/checklists/requirements.md`
2. Verify all acceptance criteria from `spec.md` met
3. Confirm constitution compliance (especially Principle VIII)

---

## PR/CI Expectations

### Pull Request Requirements

- [ ] Constitution compliance verified (all 8 principles)
- [ ] Dual-language parity (C# + Python) if applicable
- [ ] Dev UI testing completed (screenshots/logs in PR description)
- [ ] OpenTelemetry enabled (telemetry events visible)
- [ ] Single-file samples (NO helper classes/abstractions)
- [ ] Checklist completed in `specs/###-feature-name/checklists/requirements.md`

### CI Checks (When Implemented)

- Linting: `pylint`, `black` (Python), `dotnet format` (C#)
- Tests: `pytest`, `xUnit`
- Constitution validation: Automated check for abstraction patterns

### Branch Strategy

- **Feature Branches**: `###-feature-name` (created by `create-new-feature.ps1`)
- **Main Branch**: Protected; requires constitution compliance review

---

## Developer Resources & Scripts

### PowerShell Automation Scripts (`.specify/scripts/powershell/`)

- **`create-new-feature.ps1`** - Creates feature branch, spec structure, and directories
  ```powershell
  .\.specify\scripts\powershell\create-new-feature.ps1 "Your feature description"
  ```

- **`check-prerequisites.ps1`** - Validates Azure CLI, Python, .NET versions
  ```powershell
  .\.specify\scripts\powershell\check-prerequisites.ps1
  ```

- **`common.ps1`** - Shared utilities (sourced by other scripts)

### AI Agent Prompts (`.github/prompts/`)

The Spec Kit workflow uses AI-assisted generation via prompt files:

- **`speckit.specify.prompt.md`** - Generates `spec.md` from natural language feature description
- **`speckit.plan.prompt.md`** - Generates `plan.md` with constitution compliance check
- **`speckit.tasks.prompt.md`** - Generates `tasks.md` organized by user story
- **`speckit.implement.prompt.md`** - Guides implementation phase with Principle VIII enforcement
- **`speckit.checklist.prompt.md`** - Generates verification checklist
- **`speckit.clarify.prompt.md`** - Clarifies ambiguous requirements
- **`speckit.analyze.prompt.md`** - Analyzes existing code for compliance
- **`speckit.constitution.prompt.md`** - Constitution enforcement guidance

### Templates (`.specify/templates/`)

- **`spec-template.md`** - User story template (prioritized P1/P2/P3, independently testable)
- **`plan-template.md`** - Implementation plan with constitution gates
- **`tasks-template.md`** - Task list organized by user story
- **`agent-file-template.md`** - Agent code template (Principle VIII compliant)
- **`checklist-template.md`** - Verification checklist template

### Key Documentation

- **`.specify/memory/constitution.md`** - The 8 non-negotiable principles (v2.0.1)
- **`microsoft-agent-sdks-comparison.md`** - Strategic comparison of Microsoft's agent SDKs
- **`specs/###-feature-name/research.md`** - Technology decisions and findings (per feature)
- **`specs/000-constitution-research/research.md`** - Constitution validation against Microsoft Learn (95% alignment)

### External Resources

- [Microsoft Agent Framework Docs](https://learn.microsoft.com/en-us/agent-framework/)
- [DevUI PyPI Package (Python)](https://pypi.org/project/agent-framework-devui/)
- [Azure AI Foundry](https://learn.microsoft.com/en-us/azure/ai-services/)
- [OpenTelemetry Python](https://opentelemetry.io/docs/instrumentation/python/)

---

## Path-Specific Instructions

**Note**: No `*.instructions.md` files currently exist. If created in the future, they should follow the pattern:

```
.github/instructions/
├── agents.instructions.md     # Rules for agents/ folder
├── workflows.instructions.md  # Rules for workflows/ folder
└── specs.instructions.md      # Rules for specs/ folder
```

Copilot will automatically apply path-specific instructions when editing files in those directories.

---

## Clarification Questions

1. **Testing Infrastructure**: Are there automated tests (`pytest`, `xUnit`) planned, or is DevUI manual testing sufficient for all acceptance criteria?

2. **C# Implementation Status**: The repository currently has no `.csproj` files or C# code. Is C# parity (Principle II) planned for future features, or is Python-only acceptable for initial phases?

3. **CI/CD Pipeline**: Is there a GitHub Actions workflow planned to enforce constitution compliance (e.g., detecting abstraction patterns that violate Principle VIII), or is this review manual?
