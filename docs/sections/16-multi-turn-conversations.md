# Task 16: Multi-Turn Conversations

**Purpose**: Manage persistent multi-turn conversations with agents using threads, enabling context retention across multiple interactions. Azure AI Foundry Agent Service automatically maintains conversation history in the cloud, eliminating the need for client-side state management.

**Prerequisites**:
- Complete [Task 4 (Threads)](04-threads.md) - Understanding thread creation and lifecycle
- Complete [Task 5 (Messages)](05-messages.md) - Understanding message creation and retrieval
- Complete [Task 6 (Runs)](06-runs.md) - Understanding agent execution

**Key Concepts**:
- **Persistent Threads**: Azure AI Foundry stores conversation history in the service (max 100,000 messages per thread)
- **Automatic Context**: Agent automatically accesses full conversation history during each run
- **Message Pagination**: Retrieve messages in chronological or reverse order with built-in pagination
- **Multiple Conversations**: Single agent supports unlimited independent threads (separate conversations)
- **Token Optimization**: Automatic truncation to fit model context windows

---

## 1. How Multi-Turn Conversations Work

### Thread Persistence Model

Azure AI Foundry Agent Service uses **persistent threads** stored in the cloud:

**Architecture**:
- **Thread**: Conversation session stored in Azure AI Foundry (NOT in your application memory)
- **Messages**: User and assistant messages appended to thread (max 100,000 per thread)
- **Runs**: Agent executes on thread, reads all messages, generates response, appends message
- **Automatic Truncation**: Service automatically truncates to fit model context window

**Contrast with Client-Side State Management**:
- ❌ **NOT required**: Storing conversation history in application memory, databases, or cache
- ✅ **Azure AI Foundry handles**: Message storage, context management, truncation logic

### Thread Lifecycle for Multi-Turn Conversations

```csharp
using Azure.AI.Agents.Persistent;
using Azure.Identity;

var client = new PersistentAgentsClient(projectEndpoint, new DefaultAzureCredential());

// Create agent
var agent = client.Administration.CreateAgent(
    model: "gpt-4.1-mini",
    name: "CustomerSupportAgent",
    instructions: "You are a helpful customer support agent. Maintain conversation context."
);

// Create thread ONCE (persists across multiple turns)
var thread = client.Threads.CreateThread(new ThreadCreationOptions
{
    Metadata = new Dictionary<string, string>
    {
        { "user_id", "user123" },
        { "session_id", Guid.NewGuid().ToString() }
    }
});

Console.WriteLine($"Thread ID: {thread.Id}"); // Save this ID for future use
// Thread ID: thread_abc123 (reusable across sessions, API calls, user requests)
```

**Turn 1: Initial Question**:
```csharp
// User asks first question
client.Messages.CreateMessage(
    thread.Id,
    MessageRole.User,
    "What's your return policy?"
);

// Run agent - reads full thread (1 message)
var run = client.Runs.CreateRun(thread.Id, agent.Id);

// Poll until complete
while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress)
{
    await Task.Delay(1000);
    run = client.Runs.GetRun(thread.Id, run.Id);
}

// Agent response automatically appended to thread
// Thread now has 2 messages: User question + Agent response
```

**Turn 2: Follow-up Question (Context Preserved)**:
```csharp
// User asks follow-up question (reference to "it" requires context from Turn 1)
client.Messages.CreateMessage(
    thread.Id,
    MessageRole.User,
    "Does it apply to sale items?"
);

// Run agent - reads FULL thread (4 messages: Turn 1 Q+A, Turn 2 Q)
var run2 = client.Runs.CreateRun(thread.Id, agent.Id);

// Poll until complete
while (run2.Status == RunStatus.Queued || run2.Status == RunStatus.InProgress)
{
    await Task.Delay(1000);
    run2 = client.Runs.GetRun(thread.Id, run2.Id);
}

// Agent understands "it" refers to return policy from Turn 1
// Thread now has 4 messages: Turn 1 Q+A, Turn 2 Q+A
```

**Key Points**:
- **Single Thread**: Same `thread.Id` used for all turns in a conversation
- **Automatic Context**: Agent reads all messages from thread (no manual history management)
- **Persistent**: Thread survives across API calls, sessions, server restarts
- **Max Messages**: 100,000 messages per thread ([Microsoft Docs](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/concepts/threads-runs-messages#threads))

---

## 2. Retrieving Conversation History

### List All Messages in Thread

**C# Example**:
```csharp
// Retrieve messages in chronological order (oldest first)
var messages = client.Messages.GetMessages(
    threadId: thread.Id,
    order: ListSortOrder.Ascending
);

foreach (var message in messages)
{
    Console.WriteLine($"{message.CreatedAt:yyyy-MM-dd HH:mm:ss} - {message.Role}:");
    
    foreach (var content in message.ContentItems)
    {
        if (content is MessageTextContent textContent)
        {
            Console.WriteLine($"  {textContent.Text}");
        }
        else if (content is MessageImageFileContent imageContent)
        {
            Console.WriteLine($"  <image: {imageContent.FileId}>");
        }
    }
}
```

**Output Example**:
```
2025-01-15 10:30:00 - user:
  What's your return policy?
2025-01-15 10:30:02 - assistant:
  Our return policy allows returns within 30 days of purchase with original receipt.
2025-01-15 10:30:10 - user:
  Does it apply to sale items?
2025-01-15 10:30:12 - assistant:
  Yes, our return policy applies to sale items as well, within the 30-day window.
```

### Pagination and Ordering

**Reverse Order (Most Recent First)**:
```csharp
// Retrieve messages in reverse chronological order (newest first)
var recentMessages = client.Messages.GetMessages(
    threadId: thread.Id,
    order: ListSortOrder.Descending
);

// Get only last 10 messages
var lastTenMessages = recentMessages.Take(10).ToList();
```

**Async Pagination**:
```csharp
// Async enumeration for large threads
await foreach (var message in client.Messages.GetMessagesAsync(
    threadId: thread.Id,
    order: ListSortOrder.Ascending))
{
    // Process message
    Console.WriteLine($"[{message.Role}]: {message.ContentItems.FirstOrDefault()}");
}
```

---

## 3. Multiple Independent Conversations

A single agent can manage **unlimited independent threads** (separate conversations).

### Pattern: Per-User Conversations

**Scenario**: Chat application with multiple users, each with their own conversation history.

```csharp
// Shared agent for all users
var agent = client.Administration.CreateAgent(
    model: "gpt-4.1-mini",
    name: "ChatbotAgent",
    instructions: "You are a friendly chatbot."
);

// User 1's conversation
var user1Thread = client.Threads.CreateThread(new ThreadCreationOptions
{
    Metadata = new Dictionary<string, string> { { "user_id", "user1" } }
});

client.Messages.CreateMessage(user1Thread.Id, MessageRole.User, "Hello!");
var run1 = client.Runs.CreateRun(user1Thread.Id, agent.Id);
// Wait for completion...

// User 2's conversation (completely independent from User 1)
var user2Thread = client.Threads.CreateThread(new ThreadCreationOptions
{
    Metadata = new Dictionary<string, string> { { "user_id", "user2" } }
});

client.Messages.CreateMessage(user2Thread.Id, MessageRole.User, "Hi there!");
var run2 = client.Runs.CreateRun(user2Thread.Id, agent.Id);
// Wait for completion...

// User 1 and User 2 have separate conversation contexts
// Agent does NOT mix conversation history between threads
```

### Pattern: Session-Based Conversations

**Scenario**: Web application where each browser session has its own conversation.

```csharp
public class ConversationService
{
    private readonly PersistentAgentsClient _client;
    private readonly Dictionary<string, string> _sessionToThreadMap = new();

    public async Task<string> ChatAsync(string sessionId, string userMessage)
    {
        // Get or create thread for this session
        if (!_sessionToThreadMap.ContainsKey(sessionId))
        {
            var thread = _client.Threads.CreateThread(new ThreadCreationOptions
            {
                Metadata = new Dictionary<string, string>
                {
                    { "session_id", sessionId },
                    { "created_at", DateTime.UtcNow.ToString("o") }
                }
            });
            _sessionToThreadMap[sessionId] = thread.Id;
        }

        string threadId = _sessionToThreadMap[sessionId];

        // Add user message to thread
        _client.Messages.CreateMessage(threadId, MessageRole.User, userMessage);

        // Run agent
        var run = _client.Runs.CreateRun(threadId, agentId);
        
        // Poll until complete
        while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress)
        {
            await Task.Delay(1000);
            run = _client.Runs.GetRun(threadId, run.Id);
        }

        // Retrieve agent's response (last message in thread)
        var messages = _client.Messages.GetMessages(threadId, order: ListSortOrder.Descending);
        var lastMessage = messages.First(m => m.Role == MessageRole.Assistant);
        
        return ((MessageTextContent)lastMessage.ContentItems.First()).Text;
    }
}
```

**Benefits**:
- **Scalability**: One agent serves millions of concurrent conversations
- **Isolation**: Each thread's context is completely separate
- **Cost Efficiency**: Share agent configuration, model deployment, and tools across all threads

---

## 4. Token Optimization Strategies

### Automatic Truncation

Azure AI Foundry automatically truncates messages to fit model context windows:

**How It Works**:
- **Model Context Window**: gpt-4.1-mini = 128K tokens, gpt-4.1 = 128K tokens
- **Automatic Truncation**: Service removes oldest messages when context exceeds limit
- **Preserved**: Recent messages (including current user message) always included

**Example**:
```csharp
// Thread has 50K tokens of conversation history
// User sends new message (1K tokens)
// Agent uses 30K tokens for response

// Total context needed: 50K + 1K + 30K = 81K tokens (within 128K limit)
// No truncation occurs

// Later: Thread has 120K tokens of conversation history
// User sends new message (1K tokens)
// Agent uses 30K tokens for response

// Total context needed: 120K + 1K + 30K = 151K tokens (exceeds 128K limit)
// Service automatically truncates oldest messages to fit within 128K
// Recent messages (including current exchange) preserved
```

### Manual Message Pruning

For long-running conversations, consider **manual pruning** to optimize costs:

**Strategy 1: Keep Last N Messages**:
```csharp
public async Task PruneThreadAsync(string threadId, int keepLastN = 20)
{
    var messages = client.Messages.GetMessages(threadId, order: ListSortOrder.Descending);
    var messagesToDelete = messages.Skip(keepLastN).ToList();

    foreach (var message in messagesToDelete)
    {
        // Note: Azure AI Foundry Agent Service does NOT support deleting individual messages
        // Workaround: Create new thread with last N messages
    }
}
```

**Strategy 2: Create New Thread (Preserve Summary)**:
```csharp
public async Task<string> SummarizeAndResetThreadAsync(string oldThreadId, string agentId)
{
    // Step 1: Generate conversation summary
    var summaryThread = client.Threads.CreateThread();
    
    client.Messages.CreateMessage(summaryThread.Id, MessageRole.User, 
        "Summarize our conversation so far in 3-5 sentences.");
    
    var summaryRun = client.Runs.CreateRun(summaryThread.Id, agentId);
    // Wait for completion...
    
    var summaryMessages = client.Messages.GetMessages(summaryThread.Id, order: ListSortOrder.Descending);
    var summary = ((MessageTextContent)summaryMessages.First(m => m.Role == MessageRole.Assistant).ContentItems.First()).Text;
    
    // Step 2: Create new thread with summary as system context
    var newThread = client.Threads.CreateThread();
    
    client.Messages.CreateMessage(newThread.Id, MessageRole.Assistant, 
        $"[Previous conversation summary: {summary}]");
    
    return newThread.Id; // Use this for future conversations
}
```

### Model Selection for Token Efficiency

**Model Context Windows**:
- **gpt-4.1-mini**: 128K tokens (recommended for most conversations)
- **gpt-4.1**: 128K tokens (higher quality, higher cost)
- **gpt-4.1-nano**: 128K tokens (fastest, lowest cost)

**Recommendation**: Use `gpt-4.1-mini` for multi-turn conversations (balances cost and quality).

---

## 5. Thread Metadata for Tracking

### Store User Context

**Use Case**: Track user ID, session ID, or conversation type for analytics and debugging.

```csharp
var thread = client.Threads.CreateThread(new ThreadCreationOptions
{
    Metadata = new Dictionary<string, string>
    {
        { "user_id", "user123" },
        { "session_id", Guid.NewGuid().ToString() },
        { "conversation_type", "customer_support" },
        { "started_at", DateTime.UtcNow.ToString("o") },
        { "user_tier", "premium" }
    }
});

// Retrieve thread later
var retrievedThread = client.Threads.GetThread(thread.Id);
var userId = retrievedThread.Metadata["user_id"];
Console.WriteLine($"Conversation for user: {userId}");
```

### Query Threads by Metadata

**Note**: Azure AI Foundry does NOT support querying threads by metadata. Implement your own mapping:

```csharp
public class ThreadMappingService
{
    private readonly Dictionary<string, string> _userToThreadMap = new();

    public string GetOrCreateThreadForUser(string userId, PersistentAgentsClient client)
    {
        if (_userToThreadMap.TryGetValue(userId, out var threadId))
        {
            return threadId; // Existing thread
        }

        // Create new thread
        var thread = client.Threads.CreateThread(new ThreadCreationOptions
        {
            Metadata = new Dictionary<string, string> { { "user_id", userId } }
        });

        _userToThreadMap[userId] = thread.Id;
        return thread.Id;
    }
}
```

---

## 6. Bring Your Own (BYO) Thread Storage

For **enterprise scenarios**, Azure AI Foundry supports **BYO thread storage** with Azure Cosmos DB:

### Why BYO Thread Storage?

**Default (Microsoft-Managed Storage)**:
- Thread data stored in Microsoft-managed storage
- Data residency: Same region as Azure AI Foundry endpoint
- Security: Logically separated per project

**BYO Storage (Azure Cosmos DB)**:
- **Full control**: Store threads in your own Azure Cosmos DB account
- **Enhanced security**: Data stays in your Azure subscription
- **Compliance**: Meet data residency and sovereignty requirements
- **Integration**: Direct access to conversation history via Cosmos DB queries

### Setup BYO Thread Storage

**Prerequisites**:
- Azure Cosmos DB for NoSQL account
- Standard Agent Setup (deployed via [Bicep template](https://github.com/azure-ai-foundry/foundry-samples/tree/main/samples/microsoft/infrastructure-setup/41-standard-agent-setup))

**Cosmos DB Containers** (created automatically):
- `thread-message-store`: User and assistant messages
- `system-thread-message-store`: Internal system messages
- `agent-entity-store`: Model inputs/outputs

**C# Usage** (same API, different storage backend):
```csharp
// No code changes required - Azure AI Foundry handles storage routing
var client = new PersistentAgentsClient(projectEndpoint, new DefaultAzureCredential());

var thread = client.Threads.CreateThread(); // Stored in YOUR Cosmos DB
client.Messages.CreateMessage(thread.Id, MessageRole.User, "Hello");
```

**Querying Cosmos DB Directly**:
```csharp
using Microsoft.Azure.Cosmos;

var cosmosClient = new CosmosClient(cosmosEndpoint, cosmosKey);
var container = cosmosClient.GetContainer("enterprise_memory", "thread-message-store");

// Query messages for specific thread
var queryDefinition = new QueryDefinition(
    "SELECT * FROM c WHERE c.threadId = @threadId ORDER BY c.createdAt ASC"
).WithParameter("@threadId", thread.Id);

var messages = await container.GetItemQueryIterator<dynamic>(queryDefinition).ReadNextAsync();
```

**Benefits**:
- **Analytics**: Run SQL queries on conversation history
- **Compliance**: Satisfy data residency requirements (e.g., GDPR, HIPAA)
- **Backup**: Standard Cosmos DB backup policies apply
- **Auditing**: Full control over access logs and security

**Docs**: [Azure Cosmos DB Integration with Azure AI Agents Service](https://learn.microsoft.com/en-us/azure/cosmos-db/gen-ai/azure-agent-service)

---

## 7. Best Practices

### Long-Running Conversations

**Problem**: Thread with 100K+ messages consumes tokens, increases latency, and may hit context limits.

**Solutions**:

1. **Periodic Summarization**:
   - Every 50-100 messages, generate a summary
   - Create new thread with summary as first message
   - Archive old thread

2. **Conversation Segmentation**:
   - Create separate threads for different topics/subtasks
   - Example: Order inquiry (thread 1), product question (thread 2), support ticket (thread 3)

3. **Message Pruning**:
   - Keep last 20-30 messages for active context
   - Archive older messages to database
   - Create new thread when pruning

### Thread Lifecycle Management

**Create Threads On-Demand**:
```csharp
// ❌ DON'T: Pre-create threads for all users
// (Wastes resources, threads may expire unused)

// ✅ DO: Create thread when user starts conversation
public async Task<string> StartConversationAsync(string userId)
{
    var thread = client.Threads.CreateThread(new ThreadCreationOptions
    {
        Metadata = new Dictionary<string, string> { { "user_id", userId } }
    });
    return thread.Id;
}
```

**Delete Inactive Threads**:
```csharp
// Delete threads after 30 days of inactivity
public async Task CleanupInactiveThreadsAsync()
{
    // Note: Azure AI Foundry does NOT provide ListThreadsAsync
    // Maintain your own thread tracking database

    foreach (var threadId in GetInactiveThreadIds())
    {
        client.Threads.DeleteThread(threadId);
    }
}
```

### Error Handling for Multi-Turn Conversations

**Scenario**: Run fails mid-conversation (rate limit, timeout, model error).

```csharp
public async Task<string> SafeChatAsync(string threadId, string agentId, string userMessage)
{
    try
    {
        // Add user message
        client.Messages.CreateMessage(threadId, MessageRole.User, userMessage);

        // Create run with retry logic
        var run = await CreateRunWithRetryAsync(threadId, agentId);

        // Poll with timeout
        var timeout = TimeSpan.FromMinutes(2);
        var stopwatch = Stopwatch.StartNew();

        while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress)
        {
            if (stopwatch.Elapsed > timeout)
            {
                client.Runs.CancelRun(threadId, run.Id);
                throw new TimeoutException("Agent run timed out");
            }

            await Task.Delay(1000);
            run = client.Runs.GetRun(threadId, run.Id);
        }

        if (run.Status == RunStatus.Failed)
        {
            throw new Exception($"Run failed: {run.LastError?.Message}");
        }

        // Retrieve response
        var messages = client.Messages.GetMessages(threadId, order: ListSortOrder.Descending);
        var lastMessage = messages.First(m => m.Role == MessageRole.Assistant);
        return ((MessageTextContent)lastMessage.ContentItems.First()).Text;
    }
    catch (Exception ex)
    {
        // Log error with thread context
        Console.WriteLine($"Error in thread {threadId}: {ex.Message}");
        
        // Return fallback response
        return "I'm having trouble processing your request. Please try again.";
    }
}
```

### Monitoring Conversation Quality

**Track Metrics**:
```csharp
public class ConversationMetrics
{
    public string ThreadId { get; set; }
    public int MessageCount { get; set; }
    public int TotalTokens { get; set; }
    public TimeSpan AverageResponseTime { get; set; }
    public int ErrorCount { get; set; }
}

public async Task<ConversationMetrics> GetMetricsAsync(string threadId)
{
    var messages = client.Messages.GetMessages(threadId).ToList();
    
    // Calculate metrics
    return new ConversationMetrics
    {
        ThreadId = threadId,
        MessageCount = messages.Count,
        // TotalTokens: Track via run.Usage after each run
        // AverageResponseTime: Track via run.CreatedAt - run.CompletedAt
    };
}
```

---

## References

- [Threads, Runs, and Messages - Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/concepts/threads-runs-messages)
- [Azure Cosmos DB Integration (BYO Thread Storage) - Microsoft Learn](https://learn.microsoft.com/en-us/azure/cosmos-db/gen-ai/azure-agent-service)
- [Trace and Observe Agents - Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/develop/trace-agents-sdk)
- [Azure AI Foundry Agent Service FAQ - Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/faq)
