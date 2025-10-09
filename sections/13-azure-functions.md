# 13. Azure Functions Tool

## Overview

The **Azure Functions tool** enables agents to invoke custom serverless functions for stateful, event-driven workflows. Unlike simple function calling (Task 8), Azure Functions tool provides durable execution, managed state, and integration with Azure services through a **Storage Queue-based architecture**.

**Key characteristics:**

- **Queue-based integration**: Agent places function calls on input queue; Azure Function listens, processes, and responds via output queue
- **Async execution**: Non-blocking, event-driven pattern (agent continues while function executes)
- **Managed state**: Functions can maintain state across invocations
- **Azure integration**: Leverage Azure bindings (Storage, Cosmos DB, Service Bus, etc.)
- **Standard setup required**: Basic agent setup not supported (requires Standard agent setup with storage account)

**Use cases:**

- Long-running operations (data processing, report generation)
- Database operations (queries, updates, transactions)
- External API integration with error handling/retries
- Workflows requiring state management

## Prerequisites

1. **Standard agent setup**: [Deploy agent with standard setup](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/environment-setup#choose-your-setup) (basic setup not supported)
2. **Azure Storage account**: For input/output queues (typically created with AI Hub)
3. **Azure Function app**: Deployed function with queue trigger
4. **RBAC roles**: Assign to AI Project's managed identity:
   - `Storage Queue Data Contributor`
   - `Storage Account Contributor`
   - `Storage Blob Data Contributor`
   - `Storage File Data Privileged Contributor`
   - `Storage Table Data Contributor`

## Simple Pattern: Queue-Based Function Tool

### Step 1: Create Azure Function (Queue Trigger)

```csharp
using Microsoft.Azure.Functions.Worker;
using Microsoft.Extensions.Logging;
using Azure.Identity;
using Azure.Storage.Queues;
using System.Text.Json;

public class FooFunction
{
    [Function("Foo")]
    public async Task Run(
        [QueueTrigger("azure-function-foo-input")] string queueMessage,
        FunctionContext context)
    {
        var logger = context.GetLogger("Foo");
        logger.LogInformation($"Processing message: {queueMessage}");
        
        // Parse input
        var input = JsonSerializer.Deserialize<FunctionInput>(queueMessage);
        
        // Process (your custom logic)
        string result = ProcessFoo(input.Query);
        
        // Send result to output queue
        var credential = new DefaultAzureCredential();
        var queueClient = new QueueClient(
            new Uri(input.OutputQueueUri),
            credential
        );
        
        var response = new FunctionResponse
        {
            Value = result,
            CorrelationId = input.CorrelationId
        };
        
        await queueClient.SendMessageAsync(
            JsonSerializer.Serialize(response)
        );
    }
    
    private string ProcessFoo(string query) => "Bar"; // Your logic here
}

public class FunctionInput
{
    public string Query { get; set; }
    public string OutputQueueUri { get; set; }
    public string CorrelationId { get; set; }
}

public class FunctionResponse
{
    public string Value { get; set; }
    public string CorrelationId { get; set; }
}
```

### Step 2: Deploy Function and Configure Managed Identity

```powershell
# Deploy function
func azure functionapp publish <function-name>

# Enable system-assigned managed identity (Azure Portal)
# Function App → Settings → Identity → System assigned → On

# Assign Storage Queue Data Contributor role
az role assignment create `
  --assignee <function-managed-identity-object-id> `
  --role "Storage Queue Data Contributor" `
  --scope /subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.Storage/storageAccounts/<storage-account>
```

### Step 3: Create Agent with Azure Function Tool

```csharp
using Azure;
using Azure.AI.Agents.Persistent;
using Azure.Identity;
using System.Text.Json;

// Environment variables
var projectEndpoint = Environment.GetEnvironmentVariable("ProjectEndpoint");
if (string.IsNullOrEmpty(projectEndpoint))
{
    throw new InvalidOperationException(
        "❌ ProjectEndpoint environment variable not set.\n" +
        "💡 Solution: Copy .env.template to .env and configure your endpoint."
    );
}

var modelDeploymentName = Environment.GetEnvironmentVariable("ModelDeploymentName");
if (string.IsNullOrEmpty(modelDeploymentName))
{
    throw new InvalidOperationException(
        "❌ ModelDeploymentName environment variable not set.\n" +
        "💡 Solution: Copy .env.template to .env and configure your model."
    );
}

var storageQueueUri = Environment.GetEnvironmentVariable("StorageQueueUri");
if (string.IsNullOrEmpty(storageQueueUri))
{
    throw new InvalidOperationException(
        "❌ StorageQueueUri environment variable not set.\n" +
        "💡 Solution: Copy .env.template to .env and configure your storage queue URI.\n" +
        "   Format: https://<storage-account>.queue.core.windows.net"
    );
}

// Create client
PersistentAgentsClient client = new(projectEndpoint, new DefaultAzureCredential());

// Define Azure Function tool
AzureFunctionToolDefinition azureFnTool = new(
    name: "foo",
    description: "Get answers from the foo bot.",
    inputBinding: new AzureFunctionBinding(
        new AzureFunctionStorageQueue(
            queueName: "azure-function-foo-input",
            storageServiceEndpoint: storageQueueUri
        )
    ),
    outputBinding: new AzureFunctionBinding(
        new AzureFunctionStorageQueue(
            queueName: "azure-function-tool-output",
            storageServiceEndpoint: storageQueueUri
        )
    ),
    parameters: BinaryData.FromObjectAsJson(
        new
        {
            Type = "object",
            Properties = new
            {
                query = new
                {
                    Type = "string",
                    Description = "The question to ask.",
                },
                outputqueueuri = new
                {
                    Type = "string",
                    Description = "The full output queue uri."
                }
            },
        },
        new JsonSerializerOptions() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase }
    )
);

// Create agent with Azure Function tool
PersistentAgent agent = client.Administration.CreateAgent(
    model: modelDeploymentName,
    name: "azure-function-agent-foo",
    instructions: "You are a helpful support agent. Use the provided function any " +
                  "time the prompt contains the string 'What would foo say?'. When you invoke " +
                  "the function, ALWAYS specify the output queue uri parameter as " +
                  $"'{storageQueueUri}/azure-function-tool-output'. Always responds with " +
                  "\"Foo says\" and then the response from the tool.",
    tools: [azureFnTool]
);

Console.WriteLine($"✅ Agent created with ID: {agent.Id}");

// Create thread and send message
PersistentAgentThread thread = client.Threads.CreateThread();
PersistentThreadMessage message = client.Messages.CreateMessage(
    thread.Id,
    MessageRole.User,
    "What would foo say?"
);

// Run agent (queue-based execution happens automatically)
ThreadRun run = client.Runs.CreateRun(thread, agent);

// Poll for completion
do
{
    Thread.Sleep(TimeSpan.FromMilliseconds(500));
    run = client.Runs.GetRun(thread.Id, run.Id);
}
while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress);

// Retrieve messages
Pageable<PersistentThreadMessage> messages = client.Messages.GetMessages(
    threadId: thread.Id,
    order: ListSortOrder.Ascending
);

foreach (PersistentThreadMessage threadMessage in messages)
{
    Console.WriteLine($"{threadMessage.CreatedAt:yyyy-MM-dd HH:mm:ss} - {threadMessage.Role}: ");
    foreach (MessageContent contentItem in threadMessage.ContentItems)
    {
        if (contentItem is MessageTextContent textItem)
        {
            Console.WriteLine(textItem.Text);
        }
    }
}

// Cleanup
client.Threads.DeleteThread(threadId: thread.Id);
client.Administration.DeleteAgent(agentId: agent.Id);
Console.WriteLine("✅ Cleanup complete");
```

## When to Use Azure Functions vs. Function Calling

| Scenario | Azure Functions Tool | Function Calling (Task 8) |
|----------|---------------------|--------------------------|
| **Execution model** | Async (queue-based) | Sync (requires_action) |
| **State management** | Durable (managed by Functions) | Stateless (no persistence) |
| **Long-running tasks** | ✅ Supported (background execution) | ❌ Not recommended (sync wait) |
| **Azure bindings** | ✅ Full support (Storage, Cosmos, etc.) | ❌ Must implement manually |
| **External APIs** | ✅ With retries/error handling | ✅ Simple requests only |
| **Setup complexity** | Higher (queues, RBAC, deployment) | Lower (define schema, handle requires_action) |
| **Cost** | Azure Functions pricing + Storage | Model API calls only |

**Decision criteria:**

- **Azure Functions Tool**: Long-running operations, database queries, complex workflows, state management needed
- **Function Calling**: Simple, fast operations (< 5 seconds), stateless transformations, immediate responses

## Key Considerations

### Queue-Based Architecture

- **Input queue**: Agent places function call with parameters + output queue URI + correlation ID
- **Azure Function**: Listens to input queue, processes message, sends result to output queue
- **Output queue**: Agent Service polls for results, matches by correlation ID
- **Async execution**: Agent continues thread/run processing while function executes in background

### Message Format

**Input message** (agent → function):

```json
{
  "Query": "What would foo say?",
  "OutputQueueUri": "https://storage-account.queue.core.windows.net/azure-function-tool-output",
  "CorrelationId": "42"
}
```

**Output message** (function → agent):

```json
{
  "Value": "Bar",
  "CorrelationId": "42"
}
```

**Critical**: `CorrelationId` must match between input and output for agent to correlate responses.

### RBAC Requirements

| Role | Scope | Purpose |
|------|-------|---------|
| `Storage Queue Data Contributor` | Storage account | AI Project reads/writes queues |
| `Storage Account Contributor` | Storage account | Create queues dynamically |
| `Storage Queue Data Contributor` | Storage account | Function writes to output queue |

Assign roles to:

- **AI Project**: System-assigned managed identity
- **Azure Function**: System-assigned managed identity

### Error Handling

- **Poison queue**: Failed messages moved to `{input-queue}-poison` after 5 retries
- **Timeouts**: Configure function timeout (default 5 minutes)
- **Agent behavior**: If function fails, agent run fails with error in `run.LastError`

## Best Practices

1. **Correlation ID**: Always include and validate `CorrelationId` in function responses

   - Mismatch causes agent to timeout waiting for response

2. **Output queue URI**: Agent instructions must specify output queue URI parameter

   ```csharp
   instructions: "When you invoke the function, ALWAYS specify the output queue uri parameter as '{storageQueueUri}/azure-function-tool-output'."
   ```

3. **Managed identity authentication**: Use `DefaultAzureCredential` (no connection strings/keys)

   ```csharp
   var queueClient = new QueueClient(new Uri(outputQueueUri), new DefaultAzureCredential());
   ```

4. **Function timeout**: Set appropriate timeout for long-running tasks

   ```json
   // host.json
   {
     "functionTimeout": "00:10:00"  // 10 minutes
   }
   ```

5. **Queue monitoring**: Monitor input/output/poison queues in Azure Portal
   - Check poison queue for failed messages
   - Verify message processing times

## Alternative: HTTP-Triggered Functions via OpenAPI

For **HTTP-triggered** Azure Functions (not queue-based), use **OpenAPI tool** (Task 15) instead:

```csharp
// HTTP-triggered function can be called via OpenAPI specification
var openApiTool = new OpenApiToolDefinition
{
    Name = "MyHttpFunction",
    Description = "HTTP-triggered Azure Function",
    SpecificationUrl = "https://my-function-app.azurewebsites.net/api/swagger.json",
    Authentication = new ManagedIdentityAuthentication()
};
```

See Task 15 for OpenAPI tool details.

## Key Takeaways

- **Azure Functions Tool = Queue-based async execution** (vs. sync function calling)
- **Standard agent setup required** (basic setup not supported)
- **Durable state management** via Azure Functions runtime
- **Azure bindings supported** (Storage, Cosmos DB, Service Bus, etc.)
- **RBAC authentication** (managed identity for AI Project + Function)
- **Correlation ID critical** for matching responses
- **Use OpenAPI tool** for HTTP-triggered functions (alternative pattern)

## References

- [Use Azure Functions with Azure AI Foundry Agent Service](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/azure-functions) - Overview and setup
- [Azure Functions code samples (C#)](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/azure-functions-samples?pivots=csharp) - Working examples
- [Azure Functions Core Tools](https://learn.microsoft.com/en-us/azure/azure-functions/functions-run-local) - Local development and deployment
