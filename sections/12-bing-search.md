# 12. Grounding with Bing Search

## Overview

The **Bing Search tool** enables agents to incorporate real-time public web data into their responses. Unlike Azure AI Search (private enterprise data) or File Search (user-uploaded documents), the Bing Search tool queries the public web for current information like news, weather, recent events, or trends.

**Key characteristics:**

- **Automatic invocation**: The agent decides when to use Bing Search based on user query intent (no manual triggering)
- **Real-time data**: Access current information from the public web
- **Citations included**: Responses include links to source websites and the Bing query executed
- **Cost per tool call**: Charged for each Bing Search invocation (agent controls frequency, may call multiple times per run)
- **Data boundary**: Customer data transferred outside Azure compliance boundary to Bing service

**Use cases:**

- "What's the latest news on renewable energy?"
- "What's the weather in Seattle today?"
- "Who won the championship game last night?"
- "What are recent trends in retail?"

## Prerequisites

1. **Bing connection resource**: Create in Azure Portal, then connect to your AI Foundry project
2. **Connection ID**: Retrieve from project settings (format: `/subscriptions/.../connections/<bing-connection-name>`)
3. **Model deployment**: GPT-4.1 family recommended for best results
4. **Legal compliance**: By creating the resource, you agree to [Bing Grounding legal terms](https://www.microsoft.com/en-us/bing/apis/grounding-legal)

## Simple Pattern: Enable Bing Search

```csharp
using Azure;
using Azure.AI.Agents.Persistent;
using Azure.Identity;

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

var bingConnectionId = Environment.GetEnvironmentVariable("BingConnectionId");
if (string.IsNullOrEmpty(bingConnectionId))
{
    throw new InvalidOperationException(
        "❌ BingConnectionId environment variable not set.\n" +
        "💡 Solution: Copy .env.template to .env and configure your Bing connection ID."
    );
}

// Create client with keyless authentication
PersistentAgentsClient agentClient = new(projectEndpoint, new DefaultAzureCredential());

// Create Bing Search tool definition
BingGroundingToolDefinition bingGroundingTool = new(
    new BingGroundingSearchToolParameters(
        [new BingGroundingSearchConfiguration(bingConnectionId)]
    )
);

// Create agent with Bing Search tool
PersistentAgent agent = agentClient.Administration.CreateAgent(
    model: modelDeploymentName,
    name: "my-bing-agent",
    instructions: "You are a helpful assistant. Use the Bing grounding tool when the user asks for latest, recent, or current information.",
    tools: [bingGroundingTool]
);

Console.WriteLine($"✅ Agent created with ID: {agent.Id}");

// Standard thread/message/run pattern (no special handling)
PersistentAgentThread thread = agentClient.Threads.CreateThread();
PersistentThreadMessage message = agentClient.Messages.CreateMessage(
    thread.Id,
    MessageRole.User,
    "How does Wikipedia explain Euler's Identity?"
);

ThreadRun run = agentClient.Runs.CreateRun(thread, agent);

// Poll for completion (standard Task 6 pattern)
do
{
    Thread.Sleep(TimeSpan.FromMilliseconds(500));
    run = agentClient.Runs.GetRun(thread.Id, run.Id);
}
while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress);

// Retrieve messages with citations (see Task 5 for citation handling)
Pageable<PersistentThreadMessage> messages = agentClient.Messages.GetMessages(
    threadId: thread.Id,
    order: ListSortOrder.Ascending
);

foreach (PersistentThreadMessage threadMessage in messages)
{
    Console.Write($"{threadMessage.CreatedAt:yyyy-MM-dd HH:mm:ss} - {threadMessage.Role}: ");
    foreach (MessageContent contentItem in threadMessage.ContentItems)
    {
        if (contentItem is MessageTextContent textItem)
        {
            // Agent messages include URI citations from Bing results
            if (threadMessage.Role == MessageRole.Agent && textItem.Annotations.Count > 0)
            {
                string annotatedText = textItem.Text;
                foreach (MessageTextAnnotation annotation in textItem.Annotations)
                {
                    if (annotation is MessageTextUriCitationAnnotation uriAnnotation)
                    {
                        annotatedText = annotatedText.Replace(
                            uriAnnotation.Text,
                            $" [see {uriAnnotation.UriCitation.Title}] ({uriAnnotation.UriCitation.Uri})"
                        );
                    }
                }
                Console.WriteLine(annotatedText);
            }
            else
            {
                Console.WriteLine(textItem.Text);
            }
        }
    }
}

// Cleanup
agentClient.Threads.DeleteThread(threadId: thread.Id);
agentClient.Administration.DeleteAgent(agentId: agent.Id);
Console.WriteLine("✅ Cleanup complete");
```

## When to Use Bing Search vs. Other Tools

| Tool | Data Source | Use When |
|------|-------------|----------|
| **Bing Search** | Public web | Real-time queries ("latest news", "current weather", "recent trends") |
| **Azure AI Search** | Private enterprise data | Internal knowledge bases, documentation, product catalogs |
| **File Search** | User-uploaded files | User-specific documents (PDFs, DOCx, code files) |

**Decision criteria:**

- **Bing Search**: User asks "what's happening now?" or "latest information"
- **Azure AI Search**: User asks "what do we know internally?" or "company policy on..."
- **File Search**: User uploads documents and asks "summarize this PDF"

## Key Considerations

### Cost Model

- **Charged per tool call**: Each time the agent invokes Bing Search (NOT per individual Bing query)
- **Multi-invocation**: Agent may call Bing Search multiple times in a single run for more context
- **Automatic control**: Agent decides invocation frequency (you cannot manually control)
- **Pricing**: See [Bing Grounding pricing page](https://www.microsoft.com/en-us/bing/apis/grounding-pricing)

### Compliance and Data Boundaries

- **Data transfer**: Customer data (user queries) transferred outside Azure compliance boundary to Bing service
- **Citation requirements**: Must display citations per [Bing Use and Display Requirements](https://www.microsoft.com/en-us/bing/apis/grounding-legal#use-and-display-requirements)
- **Legal terms**: By creating Bing connection, you agree to Bing Grounding legal terms

### Tool Behavior

- **Automatic invocation**: Agent evaluates user query intent and instructions to decide if Bing Search needed
- **No manual control**: Cannot force Bing Search for specific queries (agent decides based on intent)
- **Output handling**: Agent returns AI-generated response with citations (raw tool output NOT exposed)
- **One tool limit**: Can only add one Bing Search tool instance per agent (cannot add multiple)

## Best Practices

1. **System instructions**: Describe when to use Bing Search

   ```csharp
   instructions: "Use the Bing grounding tool when the user asks for latest, recent, or current information about trends, news, weather, or events."
   ```

2. **Trigger keywords**: Include examples in instructions
   - "latest", "recent", "current", "today", "now"
   - "what's happening", "breaking news", "weather"
   - "trends", "competitors", "industry updates"

3. **Citation display**: Always render citations (legal requirement)
   - See code example above for `MessageTextUriCitationAnnotation` handling
   - Citations include source title, URL, and link to Bing query executed

4. **Cost awareness**: Monitor usage in Azure Portal
   - Agent controls invocation frequency (may call multiple times)
   - Each tool call incurs cost (not per query)

## Key Takeaways

- **Bing Search = Real-time public web data** (vs. Azure AI Search for private enterprise data)
- **Automatic invocation**: Agent decides when to use based on query intent
- **Simple enablement**: 3 steps (create tool definition with connection ID → add to agent → standard thread/run)
- **Citations required**: Legal obligation to display source links per Bing terms
- **Cost per tool call**: Agent controls frequency (may invoke multiple times per run)
- **Data boundary**: Customer data transferred outside Azure to Bing service

## References

- [Grounding with Bing Search](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/bing-grounding) - Overview and setup guide
- [Bing Search code samples (C#)](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/how-to/tools/bing-code-samples?pivots=csharp) - Working code examples
- [Bing Grounding legal terms](https://www.microsoft.com/en-us/bing/apis/grounding-legal) - Legal requirements and citation compliance
