# Azure AI Foundry Agent Service - Learning Path Tasks

**Purpose**: Comprehensive learning guide for Azure AI Foundry Agent Service (C#)  
**Focus**: Security, authentication, Azure AI Search integration, and production patterns  
**Date**: 2025-10-08

---

## Foundation (Getting Started)

### [✅] Task 1: Setup & Authentication
**Research Queries** (Microsoft Docs Search):
1. `Azure AI Foundry Agent Service authentication DefaultAzureCredential AzureCliCredential C#`
2. `Azure AI Foundry Agent Service keyless authentication managed identity best practices`
3. `Azure AI Foundry Agent Service API key authentication security recommendations`

**Topics Covered**:
- Azure CLI authentication (`az login`)
- DefaultAzureCredential, AzureCliCredential patterns
- API key vs. keyless authentication best practices
- Token-based authentication for production

**C# Code Example**:
```csharp
using Azure.AI.Agents.Persistent;
using Azure.Identity;

var credential = new DefaultAzureCredential();
var client = new PersistentAgentsClient(
    "https://YOUR-PROJECT.services.ai.azure.com/api/projects/YOUR-PROJECT",
    credential
);
```

**Docs**: [Authentication](https://learn.microsoft.com/en-us/azure/ai-services/agents/authentication)

---

### [✅] Task 2: Create Your First Agent
**Research Queries**:
1. `Azure AI Foundry Agent Service CreateAgentAsync PersistentAgentsClient C#`
2. `Azure AI Foundry Agent Service agent configuration model deployment instructions`
3. `Azure AI Foundry Agent Service agent properties name description metadata`

**Topics Covered**:
- PersistentAgentsClient initialization
- CreateAgentAsync patterns
- Agent configuration (model, instructions, name)
- Model deployment selection (gpt-4o-mini, gpt-4)

**C# Code Example**:
```csharp
var agent = await client.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "MyFirstAgent",
    instructions: "You are a helpful assistant that explains concepts clearly.",
    description: "Learning agent for basic scenarios"
);
```

**Docs**: [Quickstart](https://learn.microsoft.com/en-us/azure/ai-services/agents/quickstart)

---

### [✅] Task 3: Agent Retrieval & Management
**Research Queries**:
1. `Azure AI Foundry Agent Service GetAgentAsync ListAgentsAsync retrieve agents C#`
2. `Azure AI Foundry Agent Service UpdateAgentAsync modify agent configuration`
3. `Azure AI Foundry Agent Service DeleteAgentAsync agent lifecycle management`

**Topics Covered**:
- GetAgentAsync, ListAgentsAsync
- UpdateAgentAsync, DeleteAgentAsync
- Agent lifecycle patterns

**C# Code Example**:
```csharp
// Retrieve agent
var agent = await client.GetAgentAsync("agent-id");

// List all agents
var agents = await client.GetAgentsAsync().ToListAsync();

// Update agent
await client.UpdateAgentAsync("agent-id", new AgentUpdateOptions
{
    Instructions = "Updated instructions"
});

// Delete agent
await client.DeleteAgentAsync("agent-id");
```

---

## Core Concepts (Conversation Patterns)

### [✅] Task 4: Threads (Conversation Sessions)
**Research Queries**:
1. `Azure AI Foundry Agent Service CreateThreadAsync conversation sessions C#`
2. `Azure AI Foundry Agent Service thread lifecycle management metadata`
3. `Azure AI Foundry Agent Service multiple threads per agent conversation isolation`

**Topics Covered**:
- CreateThreadAsync
- Thread lifecycle management
- Multiple conversations per agent

**C# Code Example**:
```csharp
var thread = await client.CreateThreadAsync(new ThreadCreationOptions
{
    Metadata = new Dictionary<string, string>
    {
        { "user_id", "user123" },
        { "session_id", "session456" }
    }
});
```

**Docs**: [Threads, Runs, Messages](https://learn.microsoft.com/en-us/azure/ai-services/agents/concepts/threads-runs-messages)

---

### [✅] Task 5: Messages
**Research Queries**:
1. `Azure AI Foundry Agent Service CreateMessageAsync user assistant messages C#`
2. `Azure AI Foundry Agent Service ListMessagesAsync GetMessageAsync message history`
3. `Azure AI Foundry Agent Service message content types text images files attachments`

**Topics Covered**:
- CreateMessageAsync (user and assistant messages)
- ListMessagesAsync, GetMessageAsync
- Message content types (text, images, files)
- Max 100K messages per thread

**C# Code Example**:
```csharp
// Create user message
await client.CreateMessageAsync(thread.Id, MessageRole.User, "Hello, how are you?");

// List messages
var messages = await client.GetMessagesAsync(thread.Id).ToListAsync();

// Get specific message
var message = await client.GetMessageAsync(thread.Id, "message-id");
```

---

### [✅] Task 6: Runs (Agent Executions)
**Research Queries**:
1. `Azure AI Foundry Agent Service CreateRunAsync run execution polling C#`
2. `Azure AI Foundry Agent Service run status queued in_progress completed requires_action failed`
3. `Azure AI Foundry Agent Service CancelRunAsync run lifecycle management`

**Topics Covered**:
- CreateRunAsync, GetRunAsync
- Run status polling (queued, in_progress, completed, requires_action, failed, cancelled, expired)
- CancelRunAsync

**C# Code Example**:
```csharp
// Create run
var run = await client.CreateRunAsync(thread.Id, agent.Id);

// Poll run status
while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress)
{
    await Task.Delay(1000);
    run = await client.GetRunAsync(thread.Id, run.Id);
}

// Cancel run if needed
if (run.Status == RunStatus.InProgress)
{
    await client.CancelRunAsync(thread.Id, run.Id);
}
```

---

### [✅] Task 7: Streaming Responses
**Research Queries**:
1. `Azure AI Foundry Agent Service streaming responses real-time C#`
2. `Azure AI Foundry Agent Service async streaming patterns IAsyncEnumerable`
3. `Azure AI Foundry Agent Service streaming events delta messages token-by-token`

**Topics Covered**:
- Real-time response delivery
- Async streaming patterns in C#
- User experience benefits

**C# Code Example**:
```csharp
await foreach (var streamEvent in client.CreateRunStreamingAsync(thread.Id, agent.Id))
{
    if (streamEvent is MessageDeltaStreamEvent deltaEvent)
    {
        Console.Write(deltaEvent.Delta.Content);
    }
}
```

**Docs**: [Streaming](https://learn.microsoft.com/en-us/azure/ai-services/agents/streaming)

---

## Tools & Capabilities (Function Calling & Built-in Tools)

### [✅] Task 8: Function Calling (Custom Tools)
**Research Queries**:
1. `Azure AI Foundry Agent Service function calling custom tools schema C#`
2. `Azure AI Foundry Agent Service requires_action run status tool outputs submit`
3. `Azure AI Foundry Agent Service function definition parameters properties required`

**Topics Covered**:
- Define function schema (name, description, parameters)
- Register functions with agent
- Handle requires_action run status
- Submit tool outputs back to agent

**C# Code Example**:
```csharp
var agent = await client.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "FunctionAgent",
    instructions: "Use the GetWeather function when asked about weather.",
    tools: new[]
    {
        new FunctionToolDefinition("GetWeather", "Gets weather for a location")
        {
            Parameters = BinaryData.FromString("""
            {
                "type": "object",
                "properties": {
                    "location": { "type": "string", "description": "City name" }
                },
                "required": ["location"]
            }
            """)
        }
    }
);

// Handle requires_action
if (run.Status == RunStatus.RequiresAction)
{
    var toolOutputs = new List<ToolOutput>();
    foreach (var toolCall in run.RequiredAction.SubmitToolOutputs.ToolCalls)
    {
        var result = GetWeather(toolCall.Function.Arguments);
        toolOutputs.Add(new ToolOutput(toolCall.Id, result));
    }
    run = await client.SubmitToolOutputsToRunAsync(thread.Id, run.Id, toolOutputs);
}
```

**Docs**: [Function Calling](https://learn.microsoft.com/en-us/azure/ai-services/agents/tools/function-calling)

---

### [✅] Task 9: Code Interpreter
**Research Queries**:
1. `Azure AI Foundry Agent Service Code Interpreter tool enable Python execution`
2. `Azure AI Foundry Agent Service Code Interpreter upload files CSV data analysis`
3. `Azure AI Foundry Agent Service Code Interpreter retrieve generated files charts`

**Topics Covered**:
- Enable Code Interpreter tool
- Python code execution in sandboxed environment
- Upload files for code execution
- Retrieve generated files (charts, CSVs)

**C# Code Example**:
```csharp
var agent = await client.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "DataAnalyst",
    instructions: "Analyze data and create visualizations.",
    tools: new[] { new CodeInterpreterToolDefinition() }
);

// Upload file for analysis
var file = await client.UploadFileAsync("data.csv", FileUploadPurpose.Agents);

// Create message with file attachment
await client.CreateMessageAsync(thread.Id, MessageRole.User, 
    "Analyze this data and create a chart",
    fileIds: new[] { file.Id });
```

**Docs**: [Code Interpreter](https://learn.microsoft.com/en-us/azure/ai-services/agents/tools/code-interpreter)

---

### [✅] Task 10: Azure AI Search Tool (Comprehensive: Setup, Integration & Security)

**NOTE**: This task covers the full Azure AI Search integration lifecycle, combining what was originally Tasks 10 (Setup & Authentication), 11 (Agent Integration), and 12 (Document-Level Security) into one comprehensive learning module.

**Research Queries**:

*Setup & Authentication (Original Task 10):*
1. `Azure AI Search role-based access control RBAC managed identity authentication`
2. `Azure AI Foundry Agent Service Azure AI Search connection keyless authentication`
3. `Azure AI Search Index Data Contributor Search Service Contributor role assignments`

*Agent Integration (Original Task 11):*
4. `Azure AI Foundry Agent Service Azure AI Search tool add to agent C#`
5. `Azure AI Search semantic search hybrid search vector search queries`
6. `Azure AI Foundry Agent Service Azure AI Search index name connection configuration`

*Document-Level Security (Original Task 12):*
7. `Azure AI Search security filters document-level access control group_ids`
8. `Azure AI Search security trimming Microsoft Entra ID groups user permissions`
9. `Azure AI Search OData filter search.in function group membership filtering`

**Topics Covered**:

*Setup & Authentication:*
- Create project connection to Azure AI Search (Portal-managed, keyless)
- Enable system-assigned managed identity on Azure AI Foundry project
- Assign Search Index Data Contributor and Search Service Contributor roles
- Enable RBAC on Azure AI Search service

*Agent Integration:*
- Add Azure AI Search tool to agent (AzureAISearchToolDefinition)
- Configure connection ID, index name, topK, filter, queryType
- Tool invocation behavior (automatic, tool_choice parameter, agent/thread/run-level overrides)
- Query patterns: Simple (keyword), Semantic (L2 reranking), Vector, Hybrid, HybridSemantic
- Hybrid search with RRF (Reciprocal Rank Fusion) ranking
- Semantic ranker requirements (k=50 minimum for optimal reranking)
- Handle search results with citations (MessageTextUriCitationAnnotation)
- One-index-per-tool limitation (use connected agents for multiple indexes)

*Document-Level Security:*
- Security Filters Pattern with group_ids field
- Index schema: Collection(Edm.String), filterable: true, retrievable: false
- Index documents with permitted group identifiers
- Dynamic filters using search.in() function (10-100x faster than OR chains)
- Extract user's Microsoft Entra ID groups from token claims
- Alternative: Microsoft Graph API for users with 200+ groups
- ASP.NET Core integration with user-specific filters

**C# Code Examples**:

*Setup (Step 4 - Connection in Azure AI Foundry Portal):*
```csharp
// Connection created via Azure AI Foundry portal (Management center → Connected resources)
// Uses project's managed identity for authentication (no API keys)
```

*Basic Agent Integration:*
```csharp
using Azure.AI.Agents.Persistent;
using Azure.Identity;

var client = new PersistentAgentsClient(projectEndpoint, new DefaultAzureCredential());

// Create search tool resource
var searchResource = new AzureAISearchToolResource(
    connectionId: "product-search-connection",  // From Portal
    indexName: "products-index"
);

// Create agent with Azure AI Search enabled
var agent = await client.Administration.CreateAgentAsync(
    model: "gpt-4.1-mini",
    name: "ProductSearchAgent",
    instructions: "Use Azure AI Search to answer questions. Always cite sources.",
    tools: [new AzureAISearchToolDefinition()],
    toolResources: new ToolResources { AzureAISearch = searchResource }
);

// Create thread and send message - agent automatically searches
var thread = await client.Threads.CreateThreadAsync();
await client.Messages.CreateMessageAsync(
    thread.Id,
    MessageRole.User,
    "What are the key features of our wireless headphones?"
);
```

*Advanced Query Types (Hybrid + Semantic):*
```csharp
var searchResource = new AzureAISearchToolResource(
    connectionId: "product-search-connection",
    indexName: "products-index",
    topK: 50,  // Semantic ranker needs 50 results as input for optimal reranking
    queryType: AzureAISearchQueryType.HybridSemantic  // Best relevance per benchmarks
);
```

*Document-Level Security (Dynamic Filters):*
```csharp
// 1. Index schema includes security field (retrievable: false prevents exposure)
// { "name": "group_ids", "type": "Collection(Edm.String)", "filterable": true, "retrievable": false }

// 2. Index documents with group permissions
// { "id": "doc1", "content": "Sensitive data", "group_ids": ["finance-team", "executives"] }

// 3. In ASP.NET Core API controller, extract user groups and build filter
public async Task<IActionResult> ChatWithAgent([FromBody] ChatRequest request)
{
    var userGroups = HttpContext.User.Claims
        .Where(c => c.Type == "groups")
        .Select(c => c.Value)
        .ToList();
    
    // Build dynamic filter using search.in() for performance (10-100x faster than OR chains)
    string filter;
    if (HttpContext.User.Identity?.IsAuthenticated == true && userGroups.Any())
    {
        var groupList = string.Join(",", userGroups);
        filter = $"group_ids/any(g: search.in(g, '{groupList}', ','))";
    }
    else
    {
        filter = "security_level eq 'public'";  // Anonymous users: public only
    }
    
    // 4. Create agent with user-specific filter
    var searchResource = new AzureAISearchToolResource(
        connectionId: "secure-docs-connection",
        indexName: "confidential-docs",
        filter: filter  // User-specific security filter
    );
    
    var agent = await _client.Administration.CreateAgentAsync(
        model: "gpt-4.1-mini",
        name: "SecureDocsAgent",
        instructions: "Answer using only documents the user can access.",
        tools: [new AzureAISearchToolDefinition()],
        toolResources: new ToolResources { AzureAISearch = searchResource }
    );
    
    // Continue with thread/message/run...
}
```

**Docs**:  
- [Azure AI Search Tool Setup](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/azure-ai-search)  
- [Document-Level Access Control](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview)  
- [Security Filters with Microsoft Entra ID](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search-with-aad)

**Documentation File**: `sections/10-azure-ai-search.md` (443 lines - comprehensive coverage)

---

### [✅] Task 11: File Search (Vector Store)

**Research Queries**:
1. `Azure AI Foundry Agent Service File Search tool vector store upload documents`
2. `Azure AI Foundry Agent Service vector store chunking strategies embedding models`
3. `Azure AI Foundry Agent Service vector store cost management expiration policies`

**Topics Covered**:
- Enable File Search tool
- Upload documents to vector store
- Chunking strategies (800 tokens, 400 overlap)
- Embedding models (text-embedding-3-large)
- Cost management and expiration policies

**C# Code Example**:
```csharp
// Create vector store
var vectorStore = await client.CreateVectorStoreAsync(new VectorStoreCreationOptions
{
    Name = "KnowledgeBase",
    ExpiresAfter = new VectorStoreExpirationPolicy
    {
        Anchor = VectorStoreExpirationAnchor.LastActiveAt,
        Days = 7
    }
});

// Upload files
var file = await client.UploadFileAsync("document.pdf", FileUploadPurpose.Agents);
await client.AddFileToVectorStoreAsync(vectorStore.Id, file.Id);

// Create agent with File Search
var agent = await client.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "KnowledgeAgent",
    instructions: "Search uploaded documents to answer questions.",
    tools: new[] { new FileSearchToolDefinition() },
    toolResources: new ToolResources
    {
        FileSearch = new FileSearchToolResources
        {
            VectorStoreIds = new[] { vectorStore.Id }
        }
    }
);
```

**Docs**: [File Search](https://learn.microsoft.com/en-us/azure/ai-services/agents/tools/file-search)

---

### [✅] Task 12: Bing Search

**Research Queries**:

1. `Azure AI Foundry Agent Service Bing Search tool web grounding enable`
2. `Azure AI Foundry Agent Service Bing Search API integration configuration`
3. `Azure AI Foundry Agent Service Bing Search real-time web data queries`

**Topics Covered**:

- Enable Bing Search tool for web grounding
- Bing Search API integration

**C# Code Example**:

```csharp
var agent = await client.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "WebSearchAgent",
    instructions: "Use Bing Search to find current information from the web.",
    tools: new[] { new BingSearchToolDefinition() }
);
```

**Docs**: [Bing Search](https://learn.microsoft.com/en-us/azure/ai-services/agents/tools/bing-search)

**Documentation File**: `sections/12-bing-search.md` (215 lines)

---

### [✅] Task 13: Azure Functions Tool

**Research Queries**:

1. `Azure AI Foundry Agent Service Azure Functions tool Storage Queue asynchronous processing`
2. `Azure AI Foundry Agent Service Azure Functions queue-based tool integration`
3. `Azure AI Foundry Agent Service Azure Functions correlation ID output queue patterns`

**Topics Covered**:

- Azure Functions tool with queue-based async execution
- Storage Queue integration (input/output queues)
- Correlation ID for response matching
- RBAC requirements (5 roles for AI Project + Function)
- When to use vs. OpenAPI tool for HTTP-triggered functions

**C# Code Example**:

```csharp
var functionTool = new AzureFunctionToolDefinition(
    name: "ProcessData",
    description: "Processes data via Azure Function with queue-based execution",
    inputBinding: new AzureFunctionBinding(
        new AzureFunctionStorageQueue(
            queueName: "function-input",
            storageServiceEndpoint: "https://mystorage.queue.core.windows.net"
        )
    ),
    outputBinding: new AzureFunctionBinding(
        new AzureFunctionStorageQueue(
            queueName: "function-output",
            storageServiceEndpoint: "https://mystorage.queue.core.windows.net"
        )
    ),
    parameters: BinaryData.FromObjectAsJson(new
    {
        Type = "object",
        Properties = new
        {
            query = new { Type = "string", Description = "The data to process" }
        }
    })
);

var agent = await client.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "FunctionAgent",
    instructions: "Call Azure Functions for long-running data processing.",
    tools: new[] { functionTool }
);
```

**Docs**: [Azure Functions Tool](https://learn.microsoft.com/en-us/azure/ai-services/agents/tools/azure-functions)

**Documentation File**: `sections/13-azure-functions.md` (377 lines - queue-based architecture)

---

### [✅] Task 14: OpenAPI Tools

**Research Queries**:

1. `Azure AI Foundry Agent Service OpenAPI tools import REST APIs specification`
2. `Azure AI Foundry Agent Service OpenAPI managed identity authentication keyless`
3. `Azure AI Foundry Agent Service OpenAPI operationId requirement server URL spec format`

**Topics Covered**:

- Import REST APIs via OpenAPI 3.0 specification
- Three authentication options: managed identity (recommended), API key, anonymous
- operationId requirement (Azure AI Foundry specific, not OpenAPI standard)
- Server URL must be in spec
- When to use vs. Function Calling vs. Azure Functions tool

**C# Code Example**:

```csharp
// Managed identity pattern (recommended)
var openApiTool = new OpenApiToolDefinition(
    name: "MyAPI",
    description: "Custom REST API",
    spec: BinaryData.FromBytes(File.ReadAllBytes("spec.json")),
    openApiAuthentication: new OpenApiManagedAuthDetails
    {
        Audience = "https://cognitiveservices.azure.com/"
    }
);

var agent = await client.Administration.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "APIAgent",
    instructions: "Use the OpenAPI tool to interact with external APIs.",
    tools: [openApiTool]
);
```

**Docs**: [OpenAPI Tools](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/openapi-spec)

**Documentation File**: `sections/14-openapi-tools.md` (271 lines - three auth patterns)

---

## Advanced Patterns (Production Scenarios)

### [ ] Task 15: Embeddings & Vector Stores
**Research Queries**:
1. `Azure AI Foundry Agent Service OpenAPI tools import REST APIs specification`
2. `Azure AI Foundry Agent Service OpenAPI managed identity authentication keyless`
3. `Azure AI Foundry Agent Service OpenAPI dynamic tool generation swagger`

**Topics Covered**:
- Import REST APIs via OpenAPI specification
- Managed Identity Authentication for OpenAPI Tools
- Enable system-assigned managed identity on Azure AI Foundry resource
- Assign proper role (e.g., Reader) to target resource
- Dynamic tool generation from specs

**C# Code Example**:
```csharp
// 1. Enable managed identity on Azure AI Foundry resource (Portal)
// 2. Assign role to target resource:
// az role assignment create --assignee <foundry-managed-identity> \
//   --role "Reader" --scope /subscriptions/<sub>/resourceGroups/<rg>/providers/<resource>

// 3. Import OpenAPI spec with managed identity auth
var openApiTool = new OpenApiToolDefinition
{
    Name = "MyAPI",
    Description = "Custom REST API",
    SpecificationUrl = "https://api.example.com/swagger.json",
    Authentication = new ManagedIdentityAuthentication()
};

var agent = await client.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "APIAgent",
    instructions: "Use the OpenAPI tool to interact with external APIs.",
    tools: new[] { openApiTool }
);
```

**Docs**: [OpenAPI Tools](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/openapi-spec)

---

## Advanced Patterns (Production Scenarios)

### [ ] Task 16: Embeddings & Vector Stores
**Research Queries**:
1. `Azure OpenAI embeddings API text-embedding-3-large C#`
2. `Azure AI Foundry Agent Service vector store programmatic management create query`
3. `Azure AI Foundry Agent Service embeddings similarity search cosine distance`

**Topics Covered**:
- Create embeddings for documents
- Manage vector stores programmatically
- Query vector stores

**C# Code Example**:
```csharp
using Azure.AI.OpenAI;

var openAiClient = new OpenAIClient(
    new Uri("https://YOUR-OPENAI.openai.azure.com/"),
    new DefaultAzureCredential()
);

var embeddings = await openAiClient.GetEmbeddingsAsync(
    "text-embedding-3-large",
    new EmbeddingsOptions("Text to embed")
);

// Use embeddings in vector store
var vectorStore = await client.CreateVectorStoreAsync(new VectorStoreCreationOptions
{
    Name = "EmbeddingsStore"
});
```

**Docs**: [Embeddings](https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/embeddings)

---

### [ ] Task 17: Multi-Turn Conversations
**Research Queries**:
1. `Azure AI Foundry Agent Service multi-turn conversation context window management`
2. `Azure AI Foundry Agent Service conversation history thread messages pagination`
3. `Azure AI Foundry Agent Service token optimization strategies context pruning`

**Topics Covered**:
- Maintain conversation history in threads
- Context window management
- Token optimization strategies

**C# Code Example**:
```csharp
// Thread automatically maintains conversation history
var thread = await client.CreateThreadAsync();

// Turn 1
await client.CreateMessageAsync(thread.Id, MessageRole.User, "What is AI?");
var run1 = await client.CreateRunAsync(thread.Id, agent.Id);
// Wait for completion...

// Turn 2 - context from Turn 1 is preserved
await client.CreateMessageAsync(thread.Id, MessageRole.User, "How is it used?");
var run2 = await client.CreateRunAsync(thread.Id, agent.Id);
// Agent has full conversation context

// List all messages for context review
var messages = await client.GetMessagesAsync(thread.Id).ToListAsync();
```

---

### [ ] Task 18: Error Handling & Resilience
**Research Queries**:
1. `Azure AI Foundry Agent Service error handling transient faults retry patterns C#`
2. `Azure AI Foundry Agent Service 429 rate limiting retry-after exponential backoff`
3. `Azure AI Foundry Agent Service circuit breaker patterns resilience Polly`

**Topics Covered**:
- Transient fault handling patterns
- 429 Rate limiting with retry-after headers
- Exponential backoff strategies
- Circuit breaker patterns
- SDK retry configuration

**C# Code Example**:
```csharp
using Polly;
using Polly.Extensions.Http;

// Retry policy with exponential backoff
var retryPolicy = HttpPolicyExtensions
    .HandleTransientHttpError()
    .OrResult(msg => msg.StatusCode == System.Net.HttpStatusCode.TooManyRequests)
    .WaitAndRetryAsync(
        retryCount: 3,
        sleepDurationProvider: retryAttempt => TimeSpan.FromSeconds(Math.Pow(2, retryAttempt)),
        onRetry: (outcome, timespan, retryCount, context) =>
        {
            Console.WriteLine($"Retry {retryCount} after {timespan.TotalSeconds}s");
        }
    );

// Circuit breaker
var circuitBreakerPolicy = HttpPolicyExtensions
    .HandleTransientHttpError()
    .CircuitBreakerAsync(
        handledEventsAllowedBeforeBreaking: 5,
        durationOfBreak: TimeSpan.FromSeconds(30)
    );

// Wrap agent calls with retry logic
try
{
    var run = await retryPolicy.ExecuteAsync(async () =>
        await client.CreateRunAsync(thread.Id, agent.Id)
    );
}
catch (RequestFailedException ex) when (ex.Status == 429)
{
    // Handle rate limiting
    var retryAfter = ex.GetRawResponse().Headers.TryGetValue("Retry-After", out var value) 
        ? int.Parse(value) : 60;
    await Task.Delay(TimeSpan.FromSeconds(retryAfter));
}
```

**Docs**: [Retry Guidance](https://learn.microsoft.com/en-us/azure/architecture/best-practices/retry-service-specific)

---

### [ ] Task 19: Multi-Agent Patterns
**Research Queries**:
1. `Azure AI Foundry Agent Service multi-agent orchestration agent-to-agent communication`
2. `Azure AI Foundry Agent Service specialized agents domain-specific routing patterns`
3. `Azure AI Foundry Agent Service agent coordination workflow orchestration`

**Topics Covered**:
- Agent-to-agent communication
- Specialized agents per domain
- Orchestration patterns

**C# Code Example**:
```csharp
// Create specialized agents
var researchAgent = await client.CreateAgentAsync(
    model: "gpt-4o-mini", name: "ResearchAgent",
    instructions: "Research topics and provide factual information."
);

var writingAgent = await client.CreateAgentAsync(
    model: "gpt-4o-mini", name: "WritingAgent",
    instructions: "Write clear, engaging content based on research."
);

// Orchestrator coordinates agents
public async Task<string> OrchestrateTasks(string userQuery)
{
    // Step 1: Research agent gathers information
    var researchThread = await client.CreateThreadAsync();
    await client.CreateMessageAsync(researchThread.Id, MessageRole.User, $"Research: {userQuery}");
    var researchRun = await client.CreateRunAsync(researchThread.Id, researchAgent.Id);
    // Wait for completion...
    var researchMessages = await client.GetMessagesAsync(researchThread.Id).ToListAsync();
    var researchResult = researchMessages.First(m => m.Role == MessageRole.Assistant).Content;
    
    // Step 2: Writing agent creates content
    var writingThread = await client.CreateThreadAsync();
    await client.CreateMessageAsync(writingThread.Id, MessageRole.User, 
        $"Write content based on: {researchResult}");
    var writingRun = await client.CreateRunAsync(writingThread.Id, writingAgent.Id);
    // Wait for completion...
    var writingMessages = await client.GetMessagesAsync(writingThread.Id).ToListAsync();
    
    return writingMessages.First(m => m.Role == MessageRole.Assistant).Content;
}
```

---

## Production Readiness (Security & Performance)

### [ ] Task 20: Managed Identity Best Practices
**Research Queries**:
1. `Azure managed identity system-assigned user-assigned differences when to use`
2. `Azure AI Foundry managed identity role assignments cross-resource authentication`
3. `Azure managed identity Azure AI Search Azure OpenAI Key Vault integration`

**Topics Covered**:
- System-assigned vs. User-assigned managed identities
- When to use each type
- Role assignments across resources (Azure AI Search, Azure OpenAI, Key Vault)
- Cross-resource authentication patterns

**C# Code Example**:
```csharp
// System-assigned managed identity (automatic lifecycle)
// Enabled per-resource in Azure Portal: Identity > System assigned > On

// User-assigned managed identity (shared across resources)
// Create once, assign to multiple resources

// In code, both use DefaultAzureCredential
var credential = new DefaultAzureCredential();

// DefaultAzureCredential tries in order:
// 1. Environment variables
// 2. Managed Identity (system or user-assigned)
// 3. Visual Studio / VS Code
// 4. Azure CLI
// 5. Azure PowerShell

var searchClient = new SearchClient(
    new Uri("https://my-search.search.windows.net"),
    "my-index",
    credential
);
```

**Docs**: [Managed Identities](https://learn.microsoft.com/en-us/azure/search/search-how-to-managed-identities)

---

### [ ] Task 21: Connection Configuration & Identity Brokers
**Research Queries**:
1. `Azure AI Foundry connections reusable configurations identity brokers`
2. `Azure AI Foundry hub-level project-level connections scope isolation`
3. `Azure AI Foundry connections Microsoft Entra ID passthrough authentication`

**Topics Covered**:
- Azure AI Foundry connections (reusable configurations)
- Hub-level vs. Project-level connections
- Shared authentication tokens (managed identities, API keys)
- Microsoft Entra ID passthrough for sensitive data

**C# Code Example**:
```csharp
// Connections are typically configured in Azure AI Foundry Portal
// Hub-level connection (shared across projects):
// - Azure Storage for common datasets
// - Azure Key Vault for shared secrets

// Project-level connection (isolated):
// - Azure AI Search for project-specific indexes
// - Azure SQL for project-specific databases

// In code, reference connection by name
var searchTool = new AzureAISearchToolDefinition
{
    ConnectionName = "project-search-connection", // References configured connection
    IndexName = "my-index"
};

// Connection handles authentication via:
// - Managed identity (recommended)
// - API keys (stored in Key Vault)
// - Entra ID passthrough (for sensitive data)
```

**Docs**: [Azure AI Foundry Connections](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/planning#establish-connectivity-with-other-azure-services)

---

### [ ] Task 22: Network Security & Private Endpoints
**Research Queries**:
1. `Azure AI Foundry private endpoint VNet isolation network security`
2. `Azure AI Foundry network security groups NSGs firewall rules`
3. `Azure AI Search trusted Azure services managed identity network access`

**Topics Covered**:
- Virtual Network (VNet) isolation
- Private endpoints for Azure AI Foundry
- Network Security Groups (NSGs)
- Trusted Azure services access (Azure AI Search to Azure OpenAI)

**C# Code Example**:
```csharp
// Network configuration typically done via Azure Portal or Bicep/ARM templates

// Private Endpoint setup:
// 1. Create VNet and subnet
// 2. Create Private Endpoint for Azure AI Foundry
// 3. Configure DNS resolution for private endpoint
// 4. Update NSGs to allow traffic

// In code, client automatically uses private endpoint if configured
var credential = new DefaultAzureCredential();
var client = new PersistentAgentsClient(
    "https://YOUR-PROJECT.services.ai.azure.com/api/projects/YOUR-PROJECT",
    credential
);
// If private endpoint configured, traffic routes through VNet

// Trusted services bypass for Azure AI Search:
// Azure AI Search can access Azure OpenAI via managed identity
// even with firewall enabled (trusted service exception)
```

**Docs**: [Network Security](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/configure-private-link)

---

### [ ] Task 23: Cost Optimization
**Research Queries**:
1. `Azure OpenAI token usage monitoring cost management pricing`
2. `Azure AI Foundry Agent Service model selection gpt-4o-mini vs gpt-4 cost`
3. `Azure AI Foundry Agent Service caching strategies rate limiting quotas`

**Topics Covered**:
- Token usage monitoring
- Model selection (gpt-4o-mini vs. gpt-4)
- Caching strategies
- Rate limiting

**C# Code Example**:
```csharp
// Monitor token usage from run completion
var run = await client.CreateRunAsync(thread.Id, agent.Id);
// Wait for completion...
run = await client.GetRunAsync(thread.Id, run.Id);

Console.WriteLine($"Prompt tokens: {run.Usage.PromptTokens}");
Console.WriteLine($"Completion tokens: {run.Usage.CompletionTokens}");
Console.WriteLine($"Total tokens: {run.Usage.TotalTokens}");

// Cost calculation (example rates):
// gpt-4o-mini: $0.150 per 1M input tokens, $0.600 per 1M output tokens
// gpt-4: $10.00 per 1M input tokens, $30.00 per 1M output tokens

var costGpt4oMini = (run.Usage.PromptTokens * 0.150 / 1_000_000) +
                    (run.Usage.CompletionTokens * 0.600 / 1_000_000);

// Use gpt-4o-mini for most tasks, gpt-4 only when needed
```

---

### [ ] Task 24: Monitoring & Observability
**Research Queries**:
1. `Azure Application Insights integration distributed tracing OpenTelemetry`
2. `Azure AI Foundry Agent Service telemetry logging metrics monitoring`
3. `Azure AI Foundry Agent Service custom metrics alerts dashboard`

**Topics Covered**:
- Application Insights integration
- OpenTelemetry for distributed tracing
- LLM telemetry (token counts, model name, latency)
- Custom metrics and alerts

**C# Code Example**:
```csharp
using Azure.Monitor.OpenTelemetry.AspNetCore;

// In Program.cs (ASP.NET Core)
builder.Services.AddOpenTelemetry()
    .UseAzureMonitor(options =>
    {
        options.ConnectionString = builder.Configuration["ApplicationInsights:ConnectionString"];
    });

// Log custom metrics
using System.Diagnostics;
using System.Diagnostics.Metrics;

var meter = new Meter("AgentService");
var tokenCounter = meter.CreateCounter<int>("agent.tokens.total");
var latencyHistogram = meter.CreateHistogram<double>("agent.run.duration");

// Track agent execution
var sw = Stopwatch.StartNew();
var run = await client.CreateRunAsync(thread.Id, agent.Id);
// Wait for completion...
sw.Stop();

tokenCounter.Add(run.Usage.TotalTokens, new KeyValuePair<string, object?>("model", "gpt-4o-mini"));
latencyHistogram.Record(sw.Elapsed.TotalMilliseconds, new KeyValuePair<string, object?>("status", run.Status));
```

**Docs**: [Application Insights with OpenTelemetry](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable)

---

## Summary

**Total Tasks**: 26  
**Research Queries**: 78 Microsoft Docs searches  
**Focus Areas**:
- Foundation: Authentication, agent creation, lifecycle (Tasks 1-3)
- Core Concepts: Threads, messages, runs, streaming (Tasks 4-7)
- Tools: Function calling, built-in tools, Azure AI Search (Tasks 8-17)
- Advanced: Embeddings, multi-turn, error handling, multi-agent (Tasks 18-21)
- Production: Security, networking, cost, monitoring (Tasks 22-26)

**Key Security Topics**:
- Task 10: Azure AI Search managed identity authentication
- Task 12: Document-level security filters (group_ids)
- Task 13: User authentication context in conversations
- Task 22: Managed identity best practices
- Task 23: Connection configuration & identity brokers
- Task 24: Network security & private endpoints

**Next Steps**:
1. Execute research queries for each task
2. Validate C# code examples against latest SDK
3. Build comprehensive research document with findings
4. Create final learning gist with validated examples
