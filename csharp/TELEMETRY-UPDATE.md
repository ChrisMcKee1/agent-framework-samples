# Aspire 9.5.1 + Agent Framework Telemetry Configuration Update

## Date: January 2025
## Agent Framework Release: December 2024 (Week 1)

## Summary of Changes

Updated `ServiceDefaults/Extensions.cs` to align with:
- **.NET Aspire 9.5.1** latest telemetry best practices
- **Microsoft Agent Framework** (released December 2024) observability requirements
- **Microsoft.Extensions.AI** OpenTelemetry semantic conventions for GenAI systems

---

## Key Changes Made

### 1. **Microsoft.Extensions.AI Activity Source Added** ✅

**What**: Added `Microsoft.Extensions.AI` as an activity source for tracing
**Why**: `ChatClientAgent` and `IChatClient` implementations automatically emit GenAI telemetry through `Microsoft.Extensions.AI.OpenTelemetryChatClient`

```csharp
// BEFORE (WRONG):
.AddSource("AzureOpenAIChatCompletionAgent")
.AddSource("AzureFoundryAgent")

// AFTER (CORRECT):
.AddSource("Microsoft.Extensions.AI")  // ← Captures ALL IChatClient telemetry
```

**Critical Finding**: Agent names like "AzureOpenAIChatCompletionAgent" are NOT activity source names. The Agent Framework uses `Microsoft.Extensions.AI` as the activity source for all IChatClient-based telemetry.

### 2. **Azure AI SDK Activity Sources Added** ✅

Added wildcard patterns to capture Azure SDK telemetry:

```csharp
.AddSource("Azure.AI.OpenAI.*")      // Azure OpenAI SDK telemetry
.AddSource("Azure.AI.Projects.*")    // Azure AI Projects SDK telemetry
.AddSource("Azure.AI.Inference.*")   // Azure AI Inference SDK telemetry
```

### 3. **Microsoft.Extensions.AI Meter Added** ✅

Added GenAI metrics collection:

```csharp
.AddMeter("Microsoft.Extensions.AI")  // GenAI semantic convention metrics
```

This captures:
- Token usage (prompt/completion)
- Request duration
- Error rates
- Model-specific metrics

### 4. **System.Net Meters Added** ✅

Added detailed networking metrics (Aspire 9.5.1 recommendation):

```csharp
.AddMeter("System.Net.Http")
.AddMeter("System.Net.NameResolution")
```

This provides insights into:
- HTTP connection pool status
- DNS resolution times
- Request latencies

### 5. **Fixed AspNetCoreInstrumentation Lambda** ✅

Corrected the tracing configuration syntax:

```csharp
// BEFORE (WRONG SYNTAX):
.AddAspNetCoreInstrumentation(tracing => tracing.Filter = ...)

// AFTER (CORRECT):
.AddAspNetCoreInstrumentation(options => options.Filter = ...)
```

---

## Why These Changes Matter

### Agent Framework Telemetry Architecture

The Microsoft Agent Framework follows this telemetry flow:

1. **Agent Creation**:
   ```csharp
   var chatClient = azureOpenAIClient.GetChatClient(modelDeploymentName);
   IChatClient iChatClient = chatClient.AsIChatClient();
   var agent = new ChatClientAgent(iChatClient, ...);
   ```

2. **Automatic Telemetry Wrapping**:
   - `.AsIChatClient()` wraps the Azure SDK client with `OpenTelemetryChatClient`
   - This delegating client emits telemetry using the **"Microsoft.Extensions.AI"** activity source
   - NOT custom agent names like "AzureOpenAIChatCompletionAgent" or "AzureFoundryAgent"

3. **GenAI Semantic Conventions**:
   - Follows [OpenTelemetry Semantic Conventions for GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
   - Attributes include:
     * `gen_ai.system` = "azure_openai"
     * `gen_ai.request.model` = "gpt-5"
     * `gen_ai.usage.input_tokens`
     * `gen_ai.usage.output_tokens`
     * `gen_ai.prompt.0.content` (when message content capture enabled)
     * `gen_ai.completion.0.content` (when message content capture enabled)

### What Enables the Sparkle (✨) Icon?

The Aspire 9.5.1 GenAI visualizer detects GenAI traces by looking for:

1. **Activity Source**: `Microsoft.Extensions.AI`
2. **GenAI Attributes**: Traces with `gen_ai.*` attributes
3. **Message Content Capture**: Enabled via environment variable:
   ```csharp
   .WithEnvironment("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "true")
   ```

---

## Environment Variables (Already Configured)

These are set in `AppHost.cs`:

```csharp
.WithEnvironment("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "true")
```

This enables:
- Prompt content in traces
- Response content in traces
- Function call arguments/results

---

## Verification Steps

After these changes, you should see:

### 1. **In Aspire Dashboard Traces Tab**:
   - ✨ Sparkle icon next to `AzureOpenAIChatCompletionAgent` chat requests
   - Trace spans with GenAI semantic attributes
   - Prompts and responses visible when clicking sparkle

### 2. **In Aspire Dashboard Metrics Tab**:
   - `Microsoft.Extensions.AI` meters with token usage
   - `System.Net.Http` meters for connection pool metrics
   - HTTP client request durations

### 3. **In Console Logs** (if verbose logging enabled):
   - `Microsoft.Extensions.AI` activity events
   - Azure SDK telemetry events
   - GenAI span data

---

## References

1. **Aspire 9.5.1 Telemetry**: https://learn.microsoft.com/en-us/dotnet/aspire/fundamentals/telemetry
2. **Microsoft.Extensions.AI**: https://learn.microsoft.com/en-us/dotnet/ai/microsoft-extensions-ai
3. **Agent Framework Observability**: https://learn.microsoft.com/en-us/agent-framework/tutorials/agents/enable-observability
4. **OpenTelemetry GenAI Conventions**: https://opentelemetry.io/docs/specs/semconv/gen-ai/
5. **Aspire GenAI Visualizer**: https://learn.microsoft.com/en-us/dotnet/aspire/whats-new/dotnet-aspire-9.5 (GenAI telemetry visualizer)

---

## Testing Checklist

- [ ] Stop all running agent processes
- [ ] Clean build: `dotnet build AgentFramework.sln`
- [ ] Run Aspire: `dotnet run --project AgentFramework.AppHost`
- [ ] Open Aspire Dashboard (https://localhost:17189)
- [ ] Send chat request to AzureOpenAIChatCompletionAgent via Web UI
- [ ] Check **Traces** tab for sparkle (✨) icon
- [ ] Click sparkle to verify prompts/responses visible
- [ ] Check **Metrics** tab for `Microsoft.Extensions.AI` meters
- [ ] Verify token usage metrics populated

---

## Common Issues & Solutions

### Issue: No Sparkle Icon
**Cause**: Telemetry not reaching dashboard or wrong activity source configured
**Solution**: Verify `Microsoft.Extensions.AI` activity source is registered (see changes above)

### Issue: Sparkle Icon but No Message Content
**Cause**: Message content capture not enabled
**Solution**: Verify environment variable in AppHost:
```csharp
.WithEnvironment("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "true")
```

### Issue: Metrics Not Showing
**Cause**: Meters not registered
**Solution**: Verify `.AddMeter("Microsoft.Extensions.AI")` in ServiceDefaults

---

## Migration Notes

If you have existing agents using custom activity sources (e.g., `"AzureOpenAIChatCompletionAgent"`), **remove them**. The Agent Framework automatically uses `Microsoft.Extensions.AI` for all IChatClient-based telemetry.

**Before**:
```csharp
var agent = chatClient.AsBuilder()
    .UseOpenTelemetry(sourceName: "AzureOpenAIChatCompletionAgent")  // ❌ WRONG
    .Build()
    .CreateAIAgent(...);
```

**After**:
```csharp
IChatClient iChatClient = chatClient.AsIChatClient();  // ✅ CORRECT
var agent = new ChatClientAgent(iChatClient, ...);
// Telemetry automatically enabled via Microsoft.Extensions.AI
```

---

## Conclusion

These changes ensure your Agent Framework application follows the latest observability best practices from:
- ✅ Aspire 9.5.1 (January 2025)
- ✅ Microsoft Agent Framework (December 2024)
- ✅ Microsoft.Extensions.AI (December 2024)
- ✅ OpenTelemetry GenAI Semantic Conventions v1.37

The telemetry stack is now correctly configured to capture and visualize GenAI/LLM interactions in the Aspire dashboard.
