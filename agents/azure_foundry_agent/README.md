# Azure Foundry Agent

**Learning Objective**: Understand Azure AI Foundry integration with gpt-5 model and error handling

---

## What You'll Learn

- How to configure Azure AI Foundry project endpoint
- How to specify model deployment name (gpt-5)
- How LLM telemetry captures token usage and performance
- How to handle edge cases (expired session, network issues, model errors)
- How to validate Azure CLI authentication before agent creation
- How to distinguish between authentication, network, and model errors

---

## Prerequisites

- Python 3.9-3.11 installed
- Azure CLI installed and authenticated (`az login` completed)
- agent-framework-devui installed (`pip install agent-framework-devui --pre`)
- Azure AI Foundry project with gpt-5 model deployed
- Valid Azure subscription with access to Azure AI Foundry

---

## Setup

### 1. Configure Environment Variables

Copy the template and fill in your Azure AI Foundry details:

```bash
# From the azure_foundry_agent directory
cp .env.template .env

# Edit .env with your actual values:
# - AZURE_AI_FOUNDRY_PROJECT_ENDPOINT
# - AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME
```

**Important**: The `.env` file is ignored by git (for security). Never commit it.

---

## Run This Agent

### Option 1: CLI Discovery (Recommended for Multi-Agent Projects)

```bash
# From repository root
python -m agent_framework.devui ./agents --port 8080 --tracing

# Or if devui.exe is in your PATH
devui ./agents --port 8080 --tracing
```

DevUI will discover all agents in the `./agents` directory.

### Option 2: Programmatic Launch (Single-Agent Testing)

```bash
# From repository root
python agents/azure_foundry_agent/__init__.py

# Or from this directory
cd agents/azure_foundry_agent
python __init__.py
```

---

## Expected Behavior

1. **Console Output**:
   - Azure CLI authentication validation
   - Agent initialization with Azure AI Foundry endpoint
   - DevUI server starts (if using programmatic launch)
   - Telemetry events with LLM-specific metrics

2. **Browser**:
   - DevUI launches at http://localhost:8080
   - Chat interface appears with "AzureFoundryAgent" in sidebar
   - Message input is enabled

3. **Interaction**:
   - Type "Explain how agents work in 2 sentences" and press Enter
   - Response appears within 5 seconds
   - Response demonstrates gpt-5 model capabilities

4. **LLM Telemetry Events** (console):
   - Event type: "chat"
   - **Model name: "gpt-5"** (confirms Azure AI Foundry integration)
   - **Prompt tokens**: ~15-20 (input message token count)
   - **Completion tokens**: ~30-50 (response token count)
   - **Total tokens**: sum of prompt + completion
   - **Request duration**: <5000ms (response time)
   - Status: "success"

---

## Error Handling Demonstrations

This agent demonstrates robust error handling for common edge cases:

### 1. Expired Azure CLI Session

**Scenario**: Azure CLI session expired or invalid

**Error Message**:
```
❌ Azure CLI session expired or invalid.
💡 Solution: Run 'az login' to refresh your session.
```

**How to Test**: Wait for Azure CLI session to expire (typically 90 days) or run `az logout` first.

### 2. Model Not Found

**Scenario**: Model deployment name doesn't exist in Azure AI Foundry project

**Error Message**:
```
❌ Model 'gpt-5' not found in Azure AI Foundry project.
💡 Solution: Check your model deployment name in Azure AI Foundry portal.
   Project endpoint: https://...
```

**How to Test**: Change `AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME` to a non-existent model.

### 3. Network Timeout

**Scenario**: Network connectivity issues or slow connection

**Error Message**:
```
❌ Network timeout while connecting to Azure AI Foundry.
💡 Solution: Check your network connection and try again.
   Note: Timeouts are set to 30 seconds by default.
```

**How to Test**: Disconnect network before running agent.

---

## Code Walkthrough

**File**: `agents/azure_foundry_agent/agent.py` (72 lines)

### Key Components

1. **Environment Configuration** (lines 18-26)
   ```python
   project_endpoint = os.getenv("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT", ...)
   model_deployment_name = os.getenv("AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME", "gpt-5")
   ```
   **Why**: Externalizes Azure AI Foundry configuration for different environments.

2. **Azure CLI Authentication with Validation** (lines 28-34)
   ```python
   try:
       credential = AzureCliCredential()
   except Exception as e:
       print("❌ Azure CLI authentication failed.")
       print("💡 Solution: Run 'az login' to authenticate with Azure.")
       raise
   ```
   **Why**: Validates authentication upfront before agent creation.

3. **Agent Creation with Error Handling** (lines 36-66)
   ```python
   try:
       agent = AzureAIAgentClient(...).create_agent(...)
   except ClientAuthenticationError as e:
       print("❌ Azure CLI session expired or invalid.")
       ...
   except Exception as e:
       # Distinguish between model, network, and other errors
       ...
   ```
   **Why**: Provides clear, actionable error messages for common issues.

4. **LLM Telemetry Integration** (implicit)
   - Token counts visible in DevUI console output
   - Model name confirms gpt-5 usage
   - Request duration helps optimize performance

---

## Comparison to hello_agent

| Feature | hello_agent | azure_foundry_agent |
|---------|-------------|---------------------|
| **Authentication** | Basic AzureCliCredential | Validated upfront |
| **Error Handling** | Minimal | Comprehensive (auth, network, model) |
| **Configuration** | Hardcoded with fallback | Environment-based |
| **Telemetry** | Basic | LLM-specific (token counts, model name) |
| **Learning Focus** | Basic agent creation | Azure AI Foundry patterns |

---

## Next Steps

After mastering this agent, explore:

1. **Threads and Memory**: Multi-turn conversations with state persistence
2. **Tool Calling**: Add function calling capabilities to your agent
3. **Workflow Orchestration**: Compose multiple agents into workflows
4. **Observability**: Export telemetry to Application Insights or OTLP collectors

See the [Telemetry Guide](../../docs/telemetry-guide.md) for advanced observability patterns.

---

## Key SDK Patterns

- **AzureAIAgentClient**: Azure AI Foundry client configuration
- **project_endpoint**: Azure AI Foundry project URL format (`https://<project>.services.ai.azure.com/api/projects/<project-id>`)
- **model_deployment_name**: Model selection in deployment (e.g., `gpt-5`, `gpt-4o`, `gpt-4o-mini`)
- **async_credential**: Async credential for non-blocking authentication
- **ClientAuthenticationError**: Azure authentication error handling
- **Error handling patterns**: Graceful failures for auth, network, model issues

---

## Troubleshooting

### Agent Won't Initialize

**Problem**: Agent creation fails with unclear error

**Solutions**:
1. Verify Azure CLI authentication: `az account show`
2. Check Azure AI Foundry project endpoint is correct
3. Verify model deployment name exists in Azure AI Foundry portal
4. Test network connectivity to Azure services

### No Telemetry Visible

**Problem**: Console doesn't show token counts or model name

**Solutions**:
1. Run with `--tracing` flag: `devui ./agents --port 8080 --tracing`
2. Check agent is actually calling Azure AI Foundry (not cached responses)
3. Verify OpenTelemetry is enabled in agent configuration

### DevUI Command Not Found

**Problem**: `devui` command not recognized

**Solutions**:
1. Use Python module syntax: `python -m agent_framework.devui ./agents --port 8080 --tracing`
2. Add Scripts directory to PATH: `C:\Users\<username>\AppData\Roaming\Python\Python313\Scripts`
3. Use full path to devui.exe

---

## Constitution Compliance

This agent follows all 8 Constitution Principles:

- **Principle I**: Agent-first development (working agent before complexity)
- **Principle II**: Dual-language parity (C# version in `/csharp/agents/AzureFoundryAgent/`)
- **Principle IV**: Dev UI testing as continuous validation (DevUI discoverable)
- **Principle V**: Observability and telemetry (LLM metrics visible)
- **Principle VII**: Experimentation over optimization (clear progression from hello_agent)
- **Principle VIII**: Linear code over abstraction (72 lines, single-file, no helper classes)

---

## License

MIT License - See repository root for details.
