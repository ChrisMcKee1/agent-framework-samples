# AzureOpenAIChatCompletionAgent - Basic Azure AI Foundry Agent

**Learning Objective**: Understand basic agent creation with Azure AI Foundry integration in an Aspire-orchestrated Web API

## What You'll Learn

- How to create an agent API with Azure AI Foundry
- How to use .NET user secrets for secure configuration (no secrets in code)
- How Aspire orchestrates agent services with health checks
- How AzureCliCredential works for authentication
- How to verify agent behavior via Aspire dashboard

## Prerequisites

1. **.NET 9.0 SDK** or later
2. **Azure CLI** installed and authenticated (`az login`)
3. **Azure AI Foundry project** with a deployed model (e.g., `gpt-5`)
4. **Aspire CLI** installed (`dotnet tool install -g Aspire.Cli`)

## Configuration with User Secrets

This project uses **.NET user secrets** to store sensitive configuration securely. Secrets are stored locally and NEVER committed to source control.

### Step 1: Set Your Azure AI Foundry Credentials

Run these commands in the `AgentFramework.AzureOpenAIChatCompletionAgent` directory:

```powershell
# Set your Azure AI Foundry project endpoint
dotnet user-secrets set "AzureAIFoundry:ProjectEndpoint" "https://your-project.services.ai.azure.com/api/projects/your-project"

# Set your model deployment name
dotnet user-secrets set "AzureAIFoundry:ModelDeploymentName" "gpt-5"
```

**Note**: Replace the placeholder values with your actual Azure AI Foundry configuration.

###Step 2: Verify Configuration

```powershell
# List all user secrets for this project
dotnet user-secrets list
```

You should see:
```
AzureAIFoundry:ProjectEndpoint = https://your-project.services.ai.azure.com/api/projects/your-project
AzureAIFoundry:ModelDeploymentName = gpt-5
```

### Understanding appsettings.json vs User Secrets

- **`appsettings.json`**: Contains example configuration structure (safe to commit)
- **User Secrets**: Contains actual sensitive values (stored locally, never committed)

User secrets override appsettings.json values at runtime.

## Run This Agent

### Option 1: Via Aspire Dashboard (Recommended)

From the solution root:

```powershell
cd c:\Users\chrismckee\Documents\GitHub\agent-framework\csharp\AgentFramework
aspire run
```

This will:
1. Launch the Aspire dashboard at `https://localhost:17178`
2. Start all orchestrated services (AzureOpenAIChatCompletionAgent, AzureFoundryAgent, ApiService, WebFrontend)
3. Display health checks and telemetry
4. Show logs from all services

### Option 2: Standalone (Debug)

```powershell
cd AgentFramework.AzureOpenAIChatCompletionAgent
dotnet run
```

Opens at `https://localhost:5001` (check console for actual port).

## Expected Behavior

- **Health Endpoint**: `GET /health` returns 200 OK
- **Agent Endpoint**: `POST /chat` accepts messages and returns agent responses
- **Aspire Dashboard**: Shows service running with green health status
- **Telemetry**: Console shows OpenTelemetry events (token counts, model name, timing)

## API Endpoints

### Health Check
```http
GET /health
```

Returns `200 OK` with health status.

### Chat with Agent
```http
POST /chat
Content-Type: application/json

{
  "message": "Hello, how are you?"
}
```

Returns:
```json
{
  "response": "I'm doing well, thank you for asking! How can I assist you today?"
}
```

## Key SDK Patterns

- **`PersistentAgentsClient`**: Azure AI Foundry client for persistent agents
- **`AzureCliCredential`**: Azure authentication without API keys
- **Aspire ServiceDefaults**: Configures OpenTelemetry, health checks, and logging
- **User Secrets**: Secure configuration management with `dotnet user-secrets`

## Troubleshooting

### Error: "AZURE_AI_FOUNDRY_PROJECT_ENDPOINT not set"

**Solution**: Configure user secrets (see Configuration section above).

### Error: "Azure CLI not authenticated"

**Solution**: Run `az login` to authenticate with Azure.

### Error: "Model 'gpt-5' not found"

**Solution**: Verify your model deployment name in Azure AI Foundry portal matches the configured value.

### User Secrets Not Working

**Solution**: Ensure you're in the correct project directory when running `dotnet user-secrets` commands. Verify with `dotnet user-secrets list`.

## Aspire Dashboard Features

When running via `aspire run`, the dashboard provides:

- **Resources View**: See all services and their status
- **Console Logs**: View real-time logs from each service
- **Traces**: OpenTelemetry distributed tracing
- **Metrics**: Token counts, request duration, model performance
- **Health Checks**: Automated health monitoring

## Next Steps

1. **Customize Instructions**: Modify agent behavior in `Program.cs`
2. **Add Tools**: Implement function calling for agent capabilities
3. **Multi-Agent Workflows**: Coordinate with AzureFoundryAgent
4. **Production Deployment**: Use Azure Container Apps with Aspire deploy

## Constitution Principle VIII Compliance

This sample follows the "Linear Code Over Abstraction" principle:
- Single `Program.cs` file with top-to-bottom logic
- No helper classes, base classes, or abstractions
- Raw SDK patterns exposed for learning
- <100 lines of core agent code

Configuration and API infrastructure are exceptions (necessary for Aspire + Web API hosting).
