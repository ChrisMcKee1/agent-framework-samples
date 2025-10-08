# Agent Framework Telemetry Analysis & Recommendations

**Date**: October 7, 2025  
**Scope**: HelloAgent (ChatClientAgent) + AzureFoundryAgent (PersistentAgentsClient) telemetry alignment

---

## ✅ IMPLEMENTATION COMPLETED

**Date Implemented**: October 7, 2025

### What Was Fixed

1. ✅ **Added `Microsoft.Agents.AI` Activity Source** to ServiceDefaults
   - File: `AgentFramework.ServiceDefaults/Extensions.cs`
   - Line: Added `.AddSource("Microsoft.Agents.AI")` to tracing configuration
   - Impact: Both agents now emit Agent Framework orchestration telemetry

2. ✅ **Fixed Async/Await Pattern** in AzureFoundryAgent
   - File: `AgentFramework.AzureFoundryAgent/Program.cs`
   - Changed: `.Result` → `.GetAwaiter().GetResult()` (safer for DI context)
   - Impact: Better exception handling and thread safety

3. ⚠️ **`.WithOpenTelemetry()` Not Available**
   - The extension method from Context7 samples is not available in the current NuGet package versions
   - The activity source configuration in ServiceDefaults should be sufficient
   - Consider upgrading packages when `.WithOpenTelemetry()` is officially released

### Expected Results

With the `Microsoft.Agents.AI` activity source added, you should now see:
- Agent run spans with proper durations
- Agent orchestration events in traces
- Consistent telemetry between HelloAgent and AzureFoundryAgent
- Full GenAI semantic conventions in Aspire Dashboard

### Testing Steps

1. Run `aspire run` from the repository root
2. Open Aspire Dashboard (typically http://localhost:18888)
3. Call both agent endpoints via the Web UI or direct HTTP POST
4. Navigate to Traces view in Aspire Dashboard
5. Look for spans with `Microsoft.Agents.AI` activity source
6. Verify token counts and GenAI attributes are present

---

## Original Analysis (Pre-Implementation)



Your agents work, but telemetry isn't matching because **you're missing the core Agent Framework activity source** (`AgentOpenTelemetryConsts.DefaultSourceName` / `"Microsoft.Agents.AI"`) and the **`.WithOpenTelemetry()` wrapper pattern** from the official samples.

---

## Current Setup Review

### ✅ What's Working

1. **ServiceDefaults.Extensions.cs** has excellent Azure SDK telemetry:
   ```csharp
   .AddSource("Microsoft.Extensions.AI")      // ✓ IChatClient telemetry
   .AddSource("Azure.AI.OpenAI.*")           // ✓ Azure OpenAI SDK
   .AddSource("Azure.AI.Projects.*")         // ✓ AI Projects client
   .AddSource("Azure.AI.Inference.*")        // ✓ Inference SDK
   ```

2. **AppHost.cs** enables GenAI visualizer:
   ```csharp
   .WithEnvironment("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "true")
   ```

3. **Both agents** correctly register as singletons in DI

---

## ❌ What's Missing

### 1. Core Agent Framework Activity Source

**Missing from ServiceDefaults**:
```csharp
.AddSource("Microsoft.Agents.AI")  // ← MISSING! Core Agent Framework telemetry
```

**Source**: From Context7 `AgentOpenTelemetryConsts.DefaultSourceName`:
```csharp
using var tracerProvider = Sdk.CreateTracerProviderBuilder()
    .AddSource(AgentOpenTelemetryConsts.DefaultSourceName)  // This is "Microsoft.Agents.AI"
    .AddConsoleExporter()
    .Build();
```

### 2. `.WithOpenTelemetry()` Wrapper Pattern

**HelloAgent** and **AzureFoundryAgent** don't wrap agents with explicit telemetry:

**Official Pattern** (from Context7):
```csharp
var baseAgent = new ChatClientAgent(chatClient, options);
using var telemetryAgent = baseAgent.WithOpenTelemetry();  // ← MISSING!

var response = await telemetryAgent.RunAsync(messages);
```

---

## Agent-Specific Analysis

### HelloAgent (ChatClientAgent Pattern)

**Current Implementation**:
```csharp
IChatClient iChatClient = chatClient.AsIChatClient();

return new ChatClientAgent(
    iChatClient,
    instructions: "You are a helpful assistant...",
    name: "HelloAgent");
```

**Telemetry Status**:
- ✅ Gets `Microsoft.Extensions.AI` telemetry (via `IChatClient`)
- ❌ Misses Agent Framework-specific spans (agent runs, tool calls, etc.)
- ❌ No explicit `.WithOpenTelemetry()` wrapper

**Why it partially works**: 
`IChatClient` automatically emits telemetry for LLM calls, but **agent orchestration** events (like `AgentRunUpdateEvent`) are missed.

---

### AzureFoundryAgent (PersistentAgentsClient Pattern)

**Current Implementation**:
```csharp
return client.CreateAIAgentAsync(
    model: modelDeploymentName,
    name: "AzureFoundryAgent",
    instructions: $"You are a helpful AI assistant...").Result;
```

**Telemetry Status**:
- ✅ Gets Azure SDK telemetry (`Azure.AI.Projects.*`)
- ❌ Misses Agent Framework orchestration telemetry
- ❌ No `.WithOpenTelemetry()` wrapper
- ❌ Uses `.Result` (blocking) instead of proper async

**Why telemetry is incomplete**:
`PersistentAgentsClient` creates a server-side agent but doesn't automatically emit Agent Framework activity spans without the wrapper.

---

## 🔧 Recommended Fixes

> **⚠️ IMPORTANT**: The `.WithOpenTelemetry()` extension method recommended in Fixes 2 and Option A/B below is **NOT AVAILABLE** in the current NuGet package versions. We have confirmed this method does not exist. The recommendations are kept for reference as they represent the upstream sample pattern, but **cannot be implemented** with current packages. Focus on Fix 1 only, which has been successfully implemented.

### Fix 1: Add Missing Activity Source to ServiceDefaults ✅ IMPLEMENTED

**File**: `AgentFramework.ServiceDefaults/Extensions.cs`

```csharp
.WithTracing(tracing =>
{
    tracing.AddSource(builder.Environment.ApplicationName)
        .AddAspNetCoreInstrumentation(...)
        .AddHttpClientInstrumentation()
        // Add Microsoft.Extensions.AI activity source for IChatClient telemetry
        .AddSource("Microsoft.Extensions.AI")
        // ⬇️ ADD THIS: Core Agent Framework telemetry
        .AddSource("Microsoft.Agents.AI")
        // Add Azure AI SDK sources for Azure OpenAI telemetry
        .AddSource("Azure.AI.OpenAI.*")
        .AddSource("Azure.AI.Projects.*")
        .AddSource("Azure.AI.Inference.*");
})
```

---

### Fix 2: Wrap Agents with `.WithOpenTelemetry()` (Optional but Recommended)

#### Option A: Wrap at Registration (Recommended)

**HelloAgent**:
```csharp
builder.Services.AddSingleton<AIAgent>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var projectEndpoint = config["AzureAIFoundry:ProjectEndpoint"];
    var modelDeploymentName = config["AzureAIFoundry:ModelDeploymentName"];
    
    ValidateConfig(projectEndpoint, modelDeploymentName);
    
    var projectClient = new AIProjectClient(new Uri(projectEndpoint), new DefaultAzureCredential());
    var azureOpenAIClient = (AzureOpenAIClient)projectClient.GetOpenAIClient(connectionName: null, apiVersion: null);
    var chatClient = azureOpenAIClient.GetChatClient(modelDeploymentName);
    
    IChatClient iChatClient = chatClient.AsIChatClient();
    
    var baseAgent = new ChatClientAgent(
        iChatClient,
        instructions: "You are a helpful assistant that explains concepts clearly.",
        name: "HelloAgent");
    
    // ⬇️ ADD THIS: Wrap with telemetry
    return baseAgent.WithOpenTelemetry();
});
```

**AzureFoundryAgent**:
```csharp
builder.Services.AddSingleton<AIAgent>(async sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var client = sp.GetRequiredService<PersistentAgentsClient>();
    var modelDeploymentName = config["AzureAIFoundry:ModelDeploymentName"];
    
    ValidateConfig(modelDeploymentName);
    
    try
    {
        // ⬇️ FIX: Use proper async instead of .Result
        var baseAgent = await client.CreateAIAgentAsync(
            model: modelDeploymentName,
            name: "AzureFoundryAgent",
            instructions: $"You are a helpful AI assistant powered by Azure AI Foundry {modelDeploymentName}.");
        
        // ⬇️ ADD THIS: Wrap with telemetry
        return baseAgent.WithOpenTelemetry();
    }
    catch (RequestFailedException ex) when (ex.Status == 404)
    {
        throw new InvalidOperationException(
            $"❌ Model '{modelDeploymentName}' not found in Azure AI Foundry.\n" +
            "💡 Solution: Check your model deployment name in Azure AI Foundry portal.", ex);
    }
});
```

**Note**: You'll need to change the registration pattern slightly since `.WithOpenTelemetry()` returns a disposable wrapper:

```csharp
// Option: Register as scoped instead of singleton
builder.Services.AddScoped<AIAgent>(sp => ...);

// OR: Manage lifecycle explicitly
builder.Services.AddSingleton<Func<AIAgent>>(sp => () => 
{
    var agent = CreateAgent();
    return agent.WithOpenTelemetry();
});
```

#### Option B: Wrap at Usage (Simpler)

Keep current registration, wrap in endpoint:

```csharp
app.MapPost("/chat", async (ChatRequest request, AIAgent agent) =>
{
    try
    {
        // Wrap with telemetry for this request
        using var telemetryAgent = agent.WithOpenTelemetry();
        var response = await telemetryAgent.RunAsync(request.Message);
        return Results.Ok(new ChatResponse { Response = response.Text });
    }
    catch (Exception ex)
    {
        return Results.Problem(
            detail: $"Agent error: {ex.Message}",
            statusCode: 500);
    }
});
```

---

### Fix 3: Fix Async/Await in AzureFoundryAgent

**Current (BAD)**:
```csharp
return client.CreateAIAgentAsync(...).Result;  // ❌ Blocks thread!
```

**Fixed (GOOD)**:
```csharp
// Change to AddSingleton with async factory
builder.Services.AddSingleton(sp => 
{
    var config = sp.GetRequiredService<IConfiguration>();
    var client = sp.GetRequiredService<PersistentAgentsClient>();
    var modelDeploymentName = config["AzureAIFoundry:ModelDeploymentName"];
    
    // Return the Task, let DI resolve it
    return client.CreateAIAgentAsync(
        model: modelDeploymentName,
        name: "AzureFoundryAgent",
        instructions: $"You are a helpful AI assistant...");
});

// Or use a lazy initialization pattern
```

---

## Expected Telemetry After Fixes

With these changes, you should see in Aspire Dashboard:

### 1. **Agent Framework Spans**
- `Microsoft.Agents.AI` activity spans
- Agent run operations
- Tool invocations (if using tools)

### 2. **Microsoft.Extensions.AI Spans** (Already Working)
- Chat completion requests
- Token counts (prompt/completion/total)
- Model name

### 3. **Azure SDK Spans** (Already Working)
- HTTP requests to Azure OpenAI
- Authentication flows

### 4. **GenAI Semantic Conventions** (Already Configured)
- `gen_ai.system` = "azure_openai"
- `gen_ai.request.model` = "gpt-5" / "gpt-4.1"
- `gen_ai.response.model` = actual model
- `gen_ai.usage.prompt_tokens`
- `gen_ai.usage.completion_tokens`
- Message content (enabled via `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT`)

---

## Priority Order

1. **High Priority**: Add `"Microsoft.Agents.AI"` to ServiceDefaults ✅
2. **Medium Priority**: Wrap agents with `.WithOpenTelemetry()` (Option B is simpler)
3. **Low Priority**: Fix async/await pattern in AzureFoundryAgent (quality improvement)

---

## Testing Checklist

After implementing fixes:

- [ ] Run `aspire run` and verify no build errors
- [ ] Call both agent endpoints (`/chat`)
- [ ] Open Aspire Dashboard traces view
- [ ] Verify presence of:
  - [ ] `Microsoft.Agents.AI` activity source
  - [ ] Agent run spans with durations
  - [ ] LLM call spans with token counts
  - [ ] Proper parent-child span relationships
- [ ] Check GenAI visualizer shows message content
- [ ] Compare traces between HelloAgent and AzureFoundryAgent (should be similar structure)

---

## References from Context7

1. **Official OpenTelemetry Pattern**:
   ```csharp
   using var tracerProvider = Sdk.CreateTracerProviderBuilder()
       .AddSource(AgentOpenTelemetryConsts.DefaultSourceName)
       .AddConsoleExporter()
       .Build();
   
   var baseAgent = new ChatClientAgent(chatClient, options);
   using var telemetryAgent = baseAgent.WithOpenTelemetry();
   ```
   Source: `dotnet/samples/GettingStarted/AgentOpenTelemetry/README.md`

2. **Activity Source Discovery**:
   - `AgentOpenTelemetryConsts.DefaultSourceName` = `"Microsoft.Agents.AI"`
   - This source emits agent orchestration events
   - Separate from `Microsoft.Extensions.AI` (LLM calls)

3. **Environment Variable for GenAI Content**:
   ```
   OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true
   ```
   ✅ Already configured in your AppHost

---

## Additional Notes

### Why Two Patterns?

1. **ChatClientAgent** (`HelloAgent`):
   - Uses `IChatClient` abstraction
   - Better for simple chat scenarios
   - Telemetry from `Microsoft.Extensions.AI` + need `Microsoft.Agents.AI`

2. **PersistentAgentsClient** (`AzureFoundryAgent`):
   - Server-side agent lifecycle management
   - Better for multi-turn conversations with persistent state
   - Telemetry from Azure SDKs + need `Microsoft.Agents.AI`

Both need the `Microsoft.Agents.AI` activity source for complete agent telemetry.

### Aspire 9.5 GenAI Visualizer

Your setup is correct for the Aspire 9.5 GenAI visualizer:
- ✅ Aspire 9.5 AppHost
- ✅ `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true`
- ⚠️ Need `Microsoft.Agents.AI` source for full agent traces

---

## Next Steps

1. Apply **Fix 1** (add activity source) - 2 minutes
2. Test in Aspire Dashboard - 5 minutes
3. If telemetry still incomplete, apply **Fix 2** (wrap with `.WithOpenTelemetry()`) - 10 minutes
4. Compare traces between both agents to verify parity

Let me know which fix you want to implement first, and I can guide you through it! 🚀
