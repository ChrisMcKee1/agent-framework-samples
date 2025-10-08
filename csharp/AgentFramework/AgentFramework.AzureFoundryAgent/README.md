# AzureFoundryAgent - Azure AI Foundry Integration with Error Handling

**Learning Objective**: Understand comprehensive error handling patterns for Azure AI Foundry agents in an Aspire-orchestrated Web API

## What You'll Learn

- How to implement comprehensive error handling for agent APIs
- How to handle Azure CLI authentication failures gracefully
- How to distinguish between auth errors, network timeouts, and model errors
- How to provide actionable error messages to API consumers
- How to use .NET user secrets for secure configuration
- How Aspire orchestrates agent services with health checks

## Prerequisites

1. **.NET 9.0 SDK** or later
2. **Azure CLI** installed and authenticated (`az login`)
3. **Azure AI Foundry project** with a deployed model (e.g., `gpt-5`)
4. **Aspire CLI** installed (`dotnet tool install -g Aspire.Cli`)

## Configuration with User Secrets

This project uses **.NET user secrets** to store sensitive configuration securely. Secrets are stored locally and NEVER committed to source control.

### Step 1: Set Your Azure AI Foundry Credentials

Run these commands in the `AgentFramework.AzureFoundryAgent` directory:

```powershell
# Set your Azure AI Foundry project endpoint
dotnet user-secrets set "AzureAIFoundry:ProjectEndpoint" "https://your-project.services.ai.azure.com/api/projects/your-project"

# Set your model deployment name
dotnet user-secrets set "AzureAIFoundry:ModelDeploymentName" "gpt-5"
```

**Note**: Replace the placeholder values with your actual Azure AI Foundry configuration.

### Step 2: Verify Configuration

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
cd AgentFramework.AzureFoundryAgent
dotnet run
```

Opens at `https://localhost:5002` (check console for actual port).

## Expected Behavior

- **Health Endpoint**: `GET /health` returns 200 OK
- **Agent Endpoint**: `POST /chat` accepts messages and returns agent responses
- **Error Handling**: Clear error messages for auth failures, timeouts, rate limits
- **Aspire Dashboard**: Shows service running with green health status
- **Telemetry**: Console shows OpenTelemetry events (token counts, model name, timing, errors)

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
  "message": "Explain how Azure AI Foundry works in 2 sentences."
}
```

**Success Response** (200):
```json
{
  "response": "Azure AI Foundry is a platform for building and deploying AI applications with pre-built models and tools. It provides a unified interface for accessing Azure OpenAI, Azure AI Search, and other Azure services."
}
```

**Error Response - Rate Limit** (429):
```json
{
  "title": "Too Many Requests",
  "status": 429,
  "detail": "Rate limit exceeded. Please try again later."
}
```

**Error Response - Timeout** (504):
```json
{
  "title": "Gateway Timeout",
  "status": 504,
  "detail": "Request timeout. The agent took too long to respond."
}
```

**Error Response - General** (500):
```json
{
  "title": "Internal Server Error",
  "status": 500,
  "detail": "Agent error: [error message]"
}
```

## Error Handling Patterns

This agent demonstrates comprehensive error handling:

### 1. Startup Validation

**Azure CLI Authentication** (Program.cs lines 30-38):
```csharp
try
{
    credential.GetToken(new TokenRequestContext(new[] { "https://management.azure.com/.default" }));
}
catch (AuthenticationFailedException ex)
{
    throw new InvalidOperationException(
        $"❌ Azure CLI authentication failed: {ex.Message}\n" +
        "💡 Solution: Run 'az login' to authenticate with Azure CLI.", ex);
}
```

**Model Not Found** (Program.cs lines 56-59):
```csharp
catch (RequestFailedException ex) when (ex.Status == 404)
{
    throw new InvalidOperationException($"❌ Model '{modelDeploymentName}' not found in Azure AI Foundry.", ex);
}
```

**Network Timeout** (Program.cs lines 60-63):
```csharp
catch (TaskCanceledException ex)
{
    throw new InvalidOperationException("❌ Network timeout connecting to Azure AI Foundry.", ex);
}
```

### 2. Runtime Error Handling

**Rate Limiting** (429 errors):
```csharp
catch (RequestFailedException ex) when (ex.Status == 429)
{
    return Results.Problem(detail: "Rate limit exceeded. Please try again later.", statusCode: 429);
}
```

**Request Timeout** (504 errors):
```csharp
catch (TaskCanceledException)
{
    return Results.Problem(detail: "Request timeout. The agent took too long to respond.", statusCode: 504);
}
```

**General Errors** (500):
```csharp
catch (Exception ex)
{
    return Results.Problem(detail: $"Agent error: {ex.Message}", statusCode: 500);
}
```

## Key SDK Patterns

- **`PersistentAgentsClient`**: Azure AI Foundry client for persistent agents
- **`AzureCliCredential`**: Azure authentication without API keys
- **`RequestFailedException`**: Azure SDK exception for service errors
- **`AuthenticationFailedException`**: Azure Identity exception for auth failures
- **Error Categorization**: Distinguishing auth, network, rate limit, and model errors
- **Aspire ServiceDefaults**: Configures OpenTelemetry, health checks, and logging
- **User Secrets**: Secure configuration management with `dotnet user-secrets`

## Troubleshooting

### Error: "AZURE_AI_FOUNDRY_PROJECT_ENDPOINT not set"

**Symptom**: Service fails to start with configuration error.

**Solution**: Configure user secrets (see Configuration section above).

### Error: "Azure CLI authentication failed"

**Symptom**: Service fails to start with authentication error.

**Solution**: Run `az login` to authenticate with Azure CLI. Check that authentication is valid with `az account show`.

### Error: "Model 'gpt-5' not found"

**Symptom**: Service fails to start with model not found error.

**Solution**: Verify your model deployment name in Azure AI Foundry portal matches the configured value. Use `az ml model list` to see available models.

### Error: "Rate limit exceeded"

**Symptom**: API returns 429 status code.

**Solution**: Wait and retry. Consider implementing retry logic with exponential backoff. Check your Azure AI Foundry quota.

### Error: "Request timeout"

**Symptom**: API returns 504 status code.

**Solution**: Check network connectivity. Verify Azure AI Foundry service health. Consider increasing timeout values for complex prompts.

### User Secrets Not Working

**Symptom**: Configuration values not loaded at runtime.

**Solution**: Ensure you're in the correct project directory when running `dotnet user-secrets` commands. Verify with `dotnet user-secrets list`. Check that user secrets ID in `.csproj` matches the secrets storage location.

## Aspire Dashboard Features

When running via `aspire run`, the dashboard provides:

- **Resources View**: See all services and their status
- **Console Logs**: View real-time logs from each service (including error messages)
- **Traces**: OpenTelemetry distributed tracing (including failed requests)
- **Metrics**: Token counts, request duration, error rates, model performance
- **Health Checks**: Automated health monitoring with failure alerts

## Testing Error Scenarios

### 1. Test Authentication Failure

Stop the service, run `az logout`, then restart the service. You should see a clear error message about Azure CLI authentication.

### 2. Test Model Not Found

Change the model deployment name to a non-existent model (e.g., "gpt-99") in user secrets, restart the service. You should see a model not found error.

### 3. Test Rate Limiting

Send many requests rapidly to trigger Azure's rate limits. You should receive 429 responses with appropriate error messages.

### 4. Test Timeout

Send a very complex prompt that takes >30 seconds to process. You should receive a 504 timeout response.

## Next Steps

1. **Implement Retry Logic**: Add Polly for resilient HTTP calls
2. **Add Circuit Breaker**: Prevent cascading failures
3. **Structured Logging**: Use Serilog for better error tracking
4. **Monitoring**: Send errors to Application Insights
5. **Production Deployment**: Use Azure Container Apps with Aspire deploy

## Constitution Principle VIII Compliance

This sample follows the "Linear Code Over Abstraction" principle:
- Single `Program.cs` file with top-to-bottom logic (134 lines)
- No helper classes, base classes, or abstractions
- Raw SDK patterns exposed for learning
- Error handling is explicit and inline (not hidden in middleware)

Configuration and API infrastructure are exceptions (necessary for Aspire + Web API hosting).

## Differences from AzureOpenAIChatCompletionAgent

This agent demonstrates **comprehensive error handling** patterns:

1. **Startup Validation**: Tests Azure CLI authentication before agent creation
2. **Model Validation**: Catches 404 errors for non-existent models
3. **Network Error Handling**: Distinguishes timeouts from auth failures
4. **Runtime Resilience**: Handles rate limiting (429) and timeouts (504) gracefully
5. **Actionable Error Messages**: Every error includes emoji indicators and clear solutions

Use this agent as a **production-ready template** for handling real-world error scenarios.
