# OpenAPI Tools

## Overview

The **OpenAPI Specified Tool** enables agents to interact with external REST APIs by importing an OpenAPI 3.0 specification. This tool is ideal when you have existing APIs with OpenAPI specs and want to integrate them with minimal modification.

**Key Benefits:**

- Import existing OpenAPI 3.0 specifications (JSON or YAML)
- Three authentication options: managed identity (recommended), API key, or anonymous
- Standardized REST API integration with automated schema validation
- Minimal code changes to existing services

**Use Cases:**

- Integrating external REST APIs with OpenAPI specifications
- Connecting Azure services (App Service, Azure Functions with HTTP triggers)
- Exposing custom backend services to agents

## Simple Pattern: Managed Identity Authentication

This example demonstrates the recommended approach using managed identity for secure, keyless authentication.

```csharp
using Azure;
using Azure.AI.Agents.Persistent;
using Azure.Identity;
using Microsoft.Extensions.Configuration;

// Load configuration
IConfigurationRoot configuration = new ConfigurationBuilder()
    .SetBasePath(AppContext.BaseDirectory)
    .AddJsonFile("appsettings.json", optional: false, reloadOnChange: true)
    .Build();

var projectEndpoint = configuration["ProjectEndpoint"];
var modelDeploymentName = configuration["ModelDeploymentName"];

// Create client
PersistentAgentsClient client = new(projectEndpoint, new DefaultAzureCredential());

// Load OpenAPI specification (local file or URL)
BinaryData spec = BinaryData.FromBytes(File.ReadAllBytes("weather-api-spec.json"));

// Define OpenAPI tool with managed identity authentication
OpenApiManagedAuthDetails managedAuth = new()
{
    Audience = "https://cognitiveservices.azure.com/"  // Authentication scope
};

OpenApiToolDefinition openApiTool = new(
    name: "get_weather",
    description: "Retrieve weather information for a location",
    spec: spec,
    openApiAuthentication: managedAuth,
    defaultParams: ["format"]  // Optional: default parameters
);

// Create agent with OpenAPI tool
PersistentAgent agent = client.Administration.CreateAgent(
    model: modelDeploymentName,
    name: "Weather Assistant",
    instructions: "You are a helpful assistant that provides weather information. Use the get_weather tool to retrieve current weather data for locations.",
    tools: [openApiTool]
);

// Create thread and run
PersistentAgentThread thread = client.Threads.CreateThread();

PersistentThreadMessage message = client.Messages.CreateMessage(
    thread.Id,
    MessageRole.User,
    "What's the weather like in Seattle?"
);

ThreadRun run = client.Runs.CreateRun(thread, agent);

// Wait for completion
do
{
    Thread.Sleep(TimeSpan.FromMilliseconds(500));
    run = client.Runs.GetRun(thread.Id, run.Id);
}
while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress);

// Retrieve response
var messages = client.Messages.GetMessages(thread.Id, order: ListSortOrder.Ascending);
foreach (var msg in messages.Where(m => m.Role == MessageRole.Assistant))
{
    foreach (var content in msg.ContentItems.OfType<MessageTextContent>())
    {
        Console.WriteLine($"Assistant: {content.Text}");
    }
}

// Cleanup
client.Threads.DeleteThread(thread.Id);
client.Administration.DeleteAgent(agent.Id);
```

**Prerequisites:**

1. **Enable Managed Identity** on Azure AI Foundry resource (Azure portal → Identity → System assigned → On)
2. **Assign Roles** to target resource (target resource → Access Control → Add role assignment → Reader minimum → Managed identity → Azure AI services → select your AI resource)
3. **OpenAPI Spec** must include server URL and operationId for each function

## Authentication Options

### 1. Managed Identity (Recommended)

**When to Use:** Production environments requiring keyless, secure authentication.

**Setup:**

1. Enable system-assigned managed identity on Azure AI Foundry resource
2. Assign **Reader** role (minimum) to target resource via Access Control (IAM)
3. Specify audience parameter for authentication scope

```csharp
OpenApiManagedAuthDetails managedAuth = new()
{
    Audience = "https://cognitiveservices.azure.com/"
};

OpenApiToolDefinition tool = new(
    name: "my_api",
    description: "Custom REST API",
    spec: BinaryData.FromBytes(File.ReadAllBytes("spec.json")),
    openApiAuthentication: managedAuth
);
```

### 2. API Key Authentication

**When to Use:** Simpler setup, testing environments, external APIs requiring API keys.

**Setup:**

1. Create custom connection in Azure AI Foundry portal (Management center → Connections → Add)
2. Provide API key value and connection name
3. Reference connection name in code

**OpenAPI Spec Requirements:**

```json
{
  "components": {
    "securitySchemes": {
      "apiKeyHeader": {
        "type": "apiKey",
        "name": "x-api-key",
        "in": "header"
      }
    }
  }
}
```

**C# Usage:**

```csharp
OpenApiConnectionAuthDetails apiKeyAuth = new()
{
    ConnectionId = "my-api-connection"  // Connection created in portal
};

OpenApiToolDefinition tool = new(
    name: "external_api",
    description: "External API with API key",
    spec: BinaryData.FromBytes(File.ReadAllBytes("spec.json")),
    openApiAuthentication: apiKeyAuth
);
```

### 3. Anonymous Authentication

**When to Use:** Public APIs with no authentication, development/testing.

```csharp
OpenApiAnonymousAuthDetails anonAuth = new();

OpenApiToolDefinition tool = new(
    name: "public_api",
    description: "Public REST API",
    spec: BinaryData.FromBytes(File.ReadAllBytes("spec.json")),
    openApiAuthentication: anonAuth
);
```

## OpenAPI Specification Requirements

Azure AI Foundry has specific requirements beyond standard OpenAPI 3.0:

### 1. operationId Requirement

**Critical:** Although not required by OpenAPI specification, **operationId is required** for each function when using OpenAPI tools with Azure AI Foundry.

**Format:** Only letters, `-`, and `_` allowed (modify existing specs to comply)

**Why:** Descriptive operationIds help the model efficiently decide which function to use.

**Example:**

```json
{
  "paths": {
    "/weather": {
      "get": {
        "operationId": "get_weather_by_location",  // Required, descriptive
        "summary": "Get weather by location",
        "parameters": [...]
      }
    }
  }
}
```

### 2. Server URL Requirement

The OpenAPI spec **must** include a `servers` array with at least one URL (Azure AI Foundry uses this for routing).

```json
{
  "openapi": "3.0.0",
  "servers": [
    {
      "url": "https://api.example.com"
    }
  ],
  "paths": {...}
}
```

### 3. Supported Formats

- **Version:** OpenAPI 3.0 (JSON or YAML)
- **Location:** Local file, URL, or inline specification

## Portal Configuration

You can also configure OpenAPI tools through the Azure AI Foundry portal:

1. **Navigate:** Azure AI Foundry portal → Agents → Select agent
2. **Add Tool:** Setup pane → Action → Add → OpenAPI 3.0 specified tool
3. **Tool Details:**
   - Name (required)
   - Description (optional, but recommended for model decision-making)
4. **Authentication:** Select method (connection, managed identity, anonymous)
5. **Specification:** Paste OpenAPI spec (JSON or YAML)
6. **Review:** Verify details → Create tool

## When to Use OpenAPI Tools vs. Alternatives

| Tool Type | Best For | Key Characteristics |
|-----------|----------|---------------------|
| **OpenAPI Tool** | Existing REST APIs with OpenAPI specs | Import spec with minimal changes, three auth options |
| **Function Calling (Task 8)** | Custom stateless logic defined from scratch | Define schema manually, synchronous execution, full control |
| **Azure Functions Tool (Task 13)** | Long-running, stateful operations via queues | Queue-based async execution, database queries, state management |

**Choose OpenAPI Tool when:**

- You have an existing REST API with OpenAPI specification
- You want to expose HTTP-triggered Azure Functions to agents
- You need to integrate external services with existing specs
- Minimal modification to existing APIs is a priority

**Choose Function Calling when:**

- You're defining custom logic from scratch
- Operations are synchronous and stateless
- You need full control over schema and execution

**Choose Azure Functions Tool when:**

- Operations are long-running (>30 seconds)
- You need stateful execution with database/external system access
- Async event-driven architecture is appropriate

## Integration Example: App Service with Swashbuckle

To expose an existing Azure App Service as an OpenAPI tool:

**1. Add Swashbuckle NuGet packages:**

```powershell
dotnet add package Swashbuckle.AspNetCore --version 6.5.0
dotnet add package Swashbuckle.AspNetCore.Annotations --version 6.5.0
```

**2. Configure Program.cs:**

```csharp
using Swashbuckle.AspNetCore.Annotations;
using Microsoft.OpenApi.Models;

var builder = WebApplication.CreateBuilder(args);

// Add Swagger generation
builder.Services.AddSwaggerGen(c =>
{
    c.EnableAnnotations();
    
    // Register server URL for Azure AI Foundry
    var hostname = Environment.GetEnvironmentVariable("WEBSITE_HOSTNAME");
    if (!string.IsNullOrEmpty(hostname))
    {
        c.AddServer(new OpenApiServer { Url = $"https://{hostname}" });
    }
});

var app = builder.Build();

// Enable Swagger middleware
app.UseSwagger();
app.UseSwaggerUI();

app.MapGet("/weather", [SwaggerOperation(OperationId = "get_weather")] (string location) =>
{
    // Weather logic
    return Results.Ok(new { location, temperature = 72, condition = "Sunny" });
});

app.Run();
```

**3. Retrieve OpenAPI spec:**
Access `https://<your-app>.azurewebsites.net/swagger/v1/swagger.json` and use this spec when creating the OpenAPI tool.

## Best Practices

1. **Authentication Selection:**
   - Production: Use managed identity (no keys, Azure-managed security)
   - Testing: API key or anonymous (simpler setup)
   - External APIs: API key (when required by external service)

2. **operationId Naming:**
   - Use descriptive names (e.g., `get_weather_by_location` instead of `getWeather1`)
   - Follow format: letters, `-`, `_` only
   - Help the model understand when to use each function

3. **Description Quality:**
   - Provide clear tool descriptions (model uses these for decision-making)
   - Include parameter descriptions in OpenAPI spec
   - Document expected inputs/outputs

4. **Error Handling:**
   - OpenAPI tool automatically handles HTTP errors
   - Agent receives structured error responses
   - Ensure your API returns meaningful error messages

5. **Testing:**
   - Test OpenAPI spec independently first (Swagger UI, Postman)
   - Verify operationId presence and format before integration
   - Confirm server URL is accessible from Azure AI Foundry

## References

- [OpenAPI Specified Tool Overview](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/openapi-spec)
- [OpenAPI Tool Code Samples (C#)](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/openapi-spec-samples?pivots=csharp)
- [Tutorial: Integrate App Service with OpenAPI Tool](https://learn.microsoft.com/en-us/azure/app-service/tutorial-ai-agent-web-app-langgraph-foundry-node)
