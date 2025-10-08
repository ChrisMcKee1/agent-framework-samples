# Azure AI Foundry Configuration Guide

**Purpose**: Configure agents to work with Azure AI Foundry for AI model hosting

**Audience**: Developers learning the Microsoft Agent Framework

**Time to Complete**: < 5 minutes

---

## What is Azure AI Foundry?

Azure AI Foundry is Microsoft's platform for:
- Deploying and hosting AI models (GPT-4, GPT-4o, GPT-3.5, etc.)
- Managing AI projects with enterprise security and governance
- Providing REST APIs for model inference
- Integrating with Azure identity and access management

**In this learning kit**, we use Azure AI Foundry to:
- Host the gpt-5 model (or other GPT models)
- Authenticate with Azure CLI (no API keys needed)
- Capture LLM telemetry (token usage, model name, request duration)

---

## Prerequisites

1. **Azure Subscription**: Active Azure subscription with AI Foundry access
2. **Azure CLI**: Installed and authenticated (`az login` completed)
3. **Azure AI Foundry Project**: Created in Azure portal with model deployed

---

## Configuration Parameters

### 1. Project Endpoint

**Format**: `https://<project>.services.ai.azure.com/api/projects/<project-id>`

**Example**: `https://agents-foundry.services.ai.azure.com/api/projects/agents-project`

**How to Find**:
1. Open [Azure AI Foundry portal](https://ai.azure.com/)
2. Navigate to your project
3. Go to "Overview" or "Settings"
4. Copy the "Project endpoint" URL

**Required in**: Environment variable `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT`

### 2. Model Deployment Name

**Format**: String matching your deployed model name

**Examples**:
- `gpt-5` (if you deployed GPT-4 Turbo with this name)
- `gpt-4o` (GPT-4 Optimized)
- `gpt-4o-mini` (GPT-4 Optimized Mini)
- `gpt-35-turbo` (GPT-3.5 Turbo)

**How to Find**:
1. Open [Azure AI Foundry portal](https://ai.azure.com/)
2. Navigate to your project
3. Go to "Deployments" section
4. Copy the deployment name (NOT the model name)

**Required in**: Environment variable `AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME`

### 3. Authentication

**Method**: Azure CLI Credential (AzureCliCredential)

**Setup**:
```powershell
# Login to Azure
az login

# Verify authentication
az account show

# Test token retrieval
az account get-access-token --resource https://management.azure.com/
```

**Why Azure CLI Credential?**
- No API keys to manage or commit to code
- Uses existing Azure authentication
- Ideal for local development and learning
- Automatically refreshes tokens

---

## Environment Variable Configuration

### Step 1: Copy Template File

Each agent has a `.env.template` file. Copy it to `.env`:

```powershell
# From agent directory (e.g., agents/hello_agent/)
copy .env.template .env

# Or from repository root for shared config
copy .env.template .env
```

### Step 2: Edit `.env` File

Open `.env` in your editor and fill in your values:

```env
# Azure AI Foundry Configuration
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=https://your-project.services.ai.azure.com/api/projects/your-project-id
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-5
```

**Replace**:
- `your-project` with your actual project name
- `your-project-id` with your actual project ID
- `gpt-5` with your actual deployment name

### Step 3: Verify Configuration

Run the agent to test configuration:

```powershell
devui ./agents --port 8080 --tracing
```

If configuration is correct, you'll see:
- Agent initializes without errors
- DevUI launches successfully
- Agent responds to messages

If configuration is wrong, you'll see clear error messages:
```
❌ AZURE_AI_FOUNDRY_PROJECT_ENDPOINT environment variable not set.
💡 Solution: Copy .env.template to .env and configure your Azure AI Foundry endpoint.
```

---

## Configuration Patterns

### Pattern 1: Agent-Specific Configuration

Each agent has its own `.env` file:

```
agents/
├── hello_agent/
│   ├── .env              # Config specific to hello_agent
│   ├── .env.template
│   └── agent.py
└── azure_foundry_agent/
    ├── .env              # Config specific to azure_foundry_agent
    ├── .env.template
    └── agent.py
```

**Use when**: Different agents need different endpoints or models

### Pattern 2: Shared Configuration

One `.env` file at repository root:

```
.env                     # Shared config for all agents
agents/
├── hello_agent/
│   └── agent.py
└── azure_foundry_agent/
    └── agent.py
```

**Use when**: All agents use the same Azure AI Foundry project

**How it works**: DevUI automatically loads `.env` from:
1. Agent directory (first priority)
2. Parent `agents/` directory
3. Repository root (last priority)

---

## Common Errors and Solutions

### Error: "AZURE_AI_FOUNDRY_PROJECT_ENDPOINT environment variable not set"

**Cause**: `.env` file doesn't exist or variable is missing

**Solution**:
1. Check `.env` file exists: `ls .env` (should not error)
2. Open `.env` and verify `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=...` line exists
3. Ensure no typos in variable name
4. Restart DevUI to reload environment

### Error: "Azure CLI session expired or invalid"

**Cause**: Azure CLI authentication expired or not logged in

**Solution**:
```powershell
# Login again
az login

# Verify authentication
az account show
```

### Error: "Model 'gpt-5' not found in Azure AI Foundry project"

**Cause**: Deployment name doesn't match what's deployed in Azure AI Foundry

**Solution**:
1. Open [Azure AI Foundry portal](https://ai.azure.com/)
2. Go to your project → Deployments
3. Copy the exact deployment name
4. Update `.env`: `AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=<exact-name>`
5. Restart agent

### Error: "Network timeout while connecting to Azure AI Foundry"

**Cause**: Network connectivity issues or firewall blocking Azure services

**Solution**:
1. Check internet connection
2. Test Azure connectivity: `az account show`
3. Verify no VPN/proxy blocking Azure services
4. Check firewall rules allow HTTPS to `*.azure.com`

---

## Code Examples

### Python: Loading Configuration

```python
import os

# Load environment variables (DevUI does this automatically)
project_endpoint = os.getenv("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT")
model_deployment_name = os.getenv("AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME")

# Validate configuration (best practice - no fallback values)
if not project_endpoint:
    raise ValueError(
        "❌ AZURE_AI_FOUNDRY_PROJECT_ENDPOINT environment variable not set.\n"
        "💡 Solution: Copy .env.template to .env and configure your endpoint."
    )
if not model_deployment_name:
    raise ValueError(
        "❌ AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME environment variable not set.\n"
        "💡 Solution: Copy .env.template to .env and configure your model deployment name."
    )

# Use configuration
agent = AzureAIAgentClient(
    project_endpoint=project_endpoint,
    model_deployment_name=model_deployment_name,
    async_credential=AzureCliCredential()
).create_agent(...)
```

### C#: Loading Configuration (Future)

```csharp
using Azure.Identity;
using Microsoft.Agents.AI;
using System;

// Load environment variables
var projectEndpoint = Environment.GetEnvironmentVariable("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT");
var modelDeploymentName = Environment.GetEnvironmentVariable("AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME");

// Validate configuration (best practice - no fallback values)
if (string.IsNullOrEmpty(projectEndpoint))
{
    throw new InvalidOperationException(
        "❌ AZURE_AI_FOUNDRY_PROJECT_ENDPOINT environment variable not set.\n" +
        "💡 Solution: Copy .env.template to .env and configure your endpoint."
    );
}

// Use configuration
var agent = new AzureAIAgentClient(
    projectEndpoint: projectEndpoint,
    modelDeploymentName: modelDeploymentName,
    credential: new AzureCliCredential()
).CreateAgent(...);
```

---

## Security Best Practices

### ✅ DO

- **Use environment variables** for endpoints and model names
- **Use Azure CLI Credential** for authentication (no API keys)
- **Add `.env` to `.gitignore`** to prevent committing secrets
- **Provide `.env.template`** files showing required variables
- **Validate environment variables** in code with clear error messages

### ❌ DON'T

- **Never hardcode** endpoints or model names in code
- **Never use fallback values** in `os.getenv()` calls
- **Never commit** `.env` files to version control
- **Never use API keys** in learning samples (use Azure CLI Credential)
- **Never share** your `.env` file with others

---

## Advanced Configuration

### Multiple Projects

If working with multiple Azure AI Foundry projects:

```powershell
# Project 1 config
.env.project1
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=https://project1.services.ai.azure.com/...
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-4o

# Project 2 config
.env.project2
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=https://project2.services.ai.azure.com/...
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-35-turbo

# Load specific config before running
copy .env.project1 .env
devui ./agents --port 8080
```

### Environment-Specific Configuration

```powershell
# Development
.env.development
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=https://dev-project.services.ai.azure.com/...
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-4o-mini

# Production
.env.production
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=https://prod-project.services.ai.azure.com/...
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-5
```

---

## Next Steps

After configuring Azure AI Foundry:

1. **Run Your First Agent**: See [Azure Open AI Chat Completion Agent Tutorial](../agents/hello_agent/README.md)
2. **Understand Telemetry**: Read [Telemetry Guide](./telemetry-guide.md)
3. **Explore Azure AI Foundry Features**: Test different model deployments

---

## Additional Resources

- [Azure AI Foundry Documentation](https://learn.microsoft.com/en-us/azure/ai-services/)
- [Azure CLI Installation](https://aka.ms/azure-cli)
- [Azure Identity Documentation](https://learn.microsoft.com/en-us/python/api/overview/azure/identity-readme)
- [Model Deployment Guide](https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/create-resource)

---

## Reference

### Required Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT` | Azure AI Foundry project URL | `https://agents-foundry.services.ai.azure.com/api/projects/agents-project` |
| `AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME` | Deployed model name | `gpt-5`, `gpt-4o`, `gpt-35-turbo` |

### Optional Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AZURE_SUBSCRIPTION_ID` | Azure subscription ID (if multiple) | Active subscription |
| `DEVUI_PORT` | DevUI web server port | `8080` |

### Endpoint Format

```
https://<project-name>.services.ai.azure.com/api/projects/<project-id>
       └─────────────┘                                    └─────────┘
       Project name                                       Project GUID
       (chosen during creation)                           (auto-generated)
```

---

## Troubleshooting Checklist

- [ ] Azure CLI installed and authenticated (`az login`)
- [ ] `.env` file exists (copied from `.env.template`)
- [ ] `AZURE_AI_FOUNDRY_PROJECT_ENDPOINT` set in `.env`
- [ ] `AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME` set in `.env`
- [ ] Deployment name matches Azure AI Foundry portal (exact string)
- [ ] No typos in environment variable names
- [ ] DevUI restarted after `.env` changes
- [ ] Internet connection working
- [ ] No VPN/firewall blocking Azure services
