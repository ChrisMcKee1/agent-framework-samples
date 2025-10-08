# Azure Open AI Chat Completion Agent

**Learning Objective**: Understand basic agent creation and DevUI testing workflow

---

## What You'll Learn

- How to create a simple agent with Azure AI Foundry
- How to launch DevUI programmatically for testing
- How AzureCliCredential works for authentication
- How to verify agent behavior interactively
- How to read telemetry output in the console

---

## Prerequisites

- Python 3.9-3.11 installed
- Azure CLI installed and authenticated (`az login` completed)
- agent-framework-devui installed (`pip install agent-framework-devui --pre`)
- Azure AI Foundry project with gpt-5 model deployed

---

## Setup

### 1. Configure Environment Variables

Copy the template and fill in your Azure AI Foundry details:

```bash
# From the hello_agent directory
cp .env.template .env

# Edit .env with your actual values:
# - AZURE_AI_FOUNDRY_PROJECT_ENDPOINT
# - AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME
```

**Important**: The `.env` file is ignored by git (for security). Never commit it.

---

## Run This Agent

```bash
# From repository root
python agents/hello_agent/__init__.py

# Or from this directory
cd agents/hello_agent
python __init__.py
```

DevUI will automatically open in your browser at http://localhost:8080

---

## Expected Behavior

1. **Console Output**:
   - "🚀 Starting AzureOpenAIChatCompletionAgent with DevUI..."
   - "📊 Watch console for telemetry events..."
   - DevUI server starts on port 8080

2. **Browser**:
   - DevUI launches automatically
   - Chat interface appears with "AzureOpenAIChatCompletionAgent" in sidebar
   - Message input is enabled

3. **Interaction**:
   - Type "Hello, how are you?" and press Enter
   - Response appears within 5 seconds
   - Console shows telemetry events with token counts

4. **Telemetry Events** (console):
   - Event type: "chat"
   - Model name: "gpt-5"
   - Token counts (prompt, completion, total)
   - Request duration in milliseconds
   - Status: "success"

---

## Code Walkthrough

**File**: `agents/hello_agent/__init__.py` (50 lines)

### Key Components

1. **Azure CLI Credential** (lines 24-25)
   ```python
   async with AzureCliCredential() as credential:
   ```
   **Why**: Uses existing `az login` session for authentication. NO API keys needed in code.

2. **Agent Creation** (lines 27-36)
   ```python
   agent = AzureAIAgentClient(
       project_endpoint="https://agents-foundry.services.ai.azure.com/api/projects/agents-project",
       model_deployment_name="gpt-5",
       async_credential=credential
   ).create_agent(
       instructions="You are a helpful assistant that explains concepts clearly.",
       name="AzureOpenAIChatCompletionAgent"
   )
   ```
   **Why**: Hardcoded configuration for learning clarity. Shows raw SDK pattern without abstractions.

3. **DevUI Launch** (lines 38-42)
   ```python
   serve(entities=[agent], auto_open=True)
   ```
   **Why**: Programmatic launch for interactive testing. No deployment needed.

---

## Try It Yourself

1. **Modify the instructions**: Change line 35 to customize the agent's behavior
   ```python
   instructions="You are a pirate captain who explains technical concepts with nautical metaphors.",
   ```

2. **Send test messages**: In DevUI, try:
   - "Hello, how are you?"
   - "Explain what an AI agent is"
   - "What can you help me with?"

3. **View telemetry**: Check console output for:
   - Token counts (prompt + completion)
   - Model name confirmation (gpt-5)
   - Response timing

---

## Troubleshooting

### "Azure CLI session expired"
**Solution**: Run `az login` in a terminal and try again

### "ModuleNotFoundError: No module named 'agent_framework.devui'"
**Solution**: Install DevUI with `pip install agent-framework-devui --pre`

### "Connection timeout"
**Solution**: Check internet connection and Azure AI Foundry endpoint reachability

### "Port 8080 already in use"
**Solution**: Stop other services on port 8080, or modify `serve()` call:
```python
serve(entities=[agent], auto_open=True, port=8081)
```

---

## Next Steps

- **Azure AI Foundry Integration**: See [azure_foundry_agent](../azure_foundry_agent/) for error handling patterns
- **Documentation**: Read [Azure AI Foundry Configuration Guide](../../docs/azure-ai-foundry.md)
- **Telemetry**: Read [Telemetry Guide](../../docs/telemetry-guide.md) for detailed observability patterns

---

## Constitution Compliance

**Principle VIII**: This agent is a single file (50 lines) with no abstractions. All SDK code is visible top-to-bottom for learning clarity. NO helper classes, base classes, or builders.
