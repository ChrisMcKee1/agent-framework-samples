# Quickstart: Agent Framework DevUI Setup

**Target Time**: 10 minutes (Success Criteria SC-001)  
**Prerequisites**: Python 3.9-3.11, Azure CLI, text editor  
**Outcome**: Working agent testable in DevUI at http://localhost:8080

---

## Step 1: Verify Prerequisites (2 minutes)

### 1.1 Check Python Version
```powershell
python --version
# Expected output: Python 3.9.x, 3.10.x, or 3.11.x
```

**If Python not installed or wrong version**: Download from https://python.org

### 1.2 Verify Azure CLI Authentication
```powershell
az account show
# Expected output: JSON with your Azure subscription details
```

**If authentication error**: Run `az login` and complete browser authentication

**Why this matters**: The agent uses `AzureCliCredential` which requires an active Azure CLI session (NO API keys needed).

---

## Step 2: Install DevUI Package (1 minute)

```powershell
pip install agent-framework-devui --pre azure-identity azure-ai-projects
```

**Expected output**:
```
Successfully installed agent-framework-devui-X.X.X azure-identity-X.X.X ...
```

**Package details**:
- `agent-framework-devui`: Testing interface (port 8080 default)
- `azure-identity`: AzureCliCredential for authentication
- `azure-ai-projects`: Azure AI Foundry client (optional)

**Troubleshooting**:
- If pip not found → Use `python -m pip install ...`
- If permission error → Add `--user` flag or use virtual environment

---

## Step 3: Create Your First Agent (3 minutes)

### 3.1 Create Agent Directory
```powershell
mkdir agents
mkdir agents\hello_agent
cd agents\hello_agent
```

### 3.2 Create Agent File
Create `__init__.py` in `agents\hello_agent\` with this content:

```python
"""Azure Open AI Chat Completion Agent - Basic Azure AI Foundry agent with DevUI testing"""
import asyncio
from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential
from agent_framework.devui import serve

async def main():
    # Step 1: Authenticate with Azure CLI (uses existing 'az login' session)
    async with AzureCliCredential() as credential:
        
        # Step 2: Create agent with Azure AI Foundry configuration
        agent = AzureAIAgentClient(
            project_endpoint="https://agents-foundry.services.ai.azure.com/api/projects/agents-project",
            model_deployment_name="gpt-5",
            async_credential=credential
        ).create_agent(
            instructions="You are a helpful assistant that explains concepts clearly.",
            name="AzureOpenAIChatCompletionAgent"
        )
        
        # Step 3: Launch DevUI testing interface at http://localhost:8080
        serve(entities=[agent], auto_open=True)

if __name__ == "__main__":
    asyncio.run(main())
```

**Code walkthrough**:
- **Lines 1-4**: Import Agent Framework SDK and DevUI
- **Lines 8-9**: Use Azure CLI credential (NO API keys)
- **Lines 11-16**: Configure Azure AI Foundry endpoint and gpt-5 model
- **Lines 17-20**: Set agent instructions and name
- **Line 23**: Launch DevUI with agent at http://localhost:8080

---

## Step 4: Run the Agent (2 minutes)

### 4.1 Start DevUI
```powershell
python __init__.py
```

**Expected output**:
```
Starting DevUI server on http://localhost:8080
Opening browser...
```

**Browser automatically opens** to http://localhost:8080 showing the chat interface.

### 4.2 Test the Agent
1. In the web UI, type: `Hello, can you explain what you do?`
2. Press Enter or click Send
3. **Expected response** (within 5 seconds): Agent introduces itself and explains its capabilities

**Troubleshooting**:
- **Port already in use**: Another process is using port 8080. Stop it or use `--port 8081` flag
- **Authentication error**: Run `az login` to refresh Azure CLI session
- **Model not found**: Verify "gpt-5" exists in your Azure AI Foundry project

---

## Step 5: View Telemetry (2 minutes)

### 5.1 Check Console Output
Look at the terminal where you ran `python __init__.py`. You should see telemetry events like:

```
{
  "event_type": "chat",
  "agent_name": "AzureOpenAIChatCompletionAgent",
  "model_name": "gpt-5",
  "prompt_tokens": 15,
  "completion_tokens": 42,
  "total_tokens": 57,
  "duration_ms": 1234.5,
  "status": "success"
}
```

**What this shows**:
- **Token usage**: How many tokens your conversation consumed
- **Duration**: How long the LLM call took
- **Status**: Whether the call succeeded

### 5.2 Enable Enhanced Telemetry (Optional)
Stop the agent (Ctrl+C) and add this line after imports:

```python
from agent_framework.observability import setup_observability
setup_observability(enable_sensitive_data=True)  # Shows prompts/responses in logs
```

Re-run and see detailed LLM prompts/responses in console output.

---

## Success Checklist

Verify you've completed these success criteria:

- [ ] **SC-001**: Setup completed in <10 minutes
- [ ] **SC-002**: Agent authenticates with `AzureCliCredential` (NO API keys in code)
- [ ] **SC-003**: Agent responds to messages in <5 seconds
- [ ] **SC-004**: Telemetry events visible in console output
- [ ] **SC-005**: Agent code is self-contained in single file <100 lines
- [ ] **SC-006**: Agent testable via DevUI web interface (no deployment required)

---

## Next Steps

### Option A: Add More Agents
Create a second agent in `agents\weather_agent\` to test multi-agent DevUI discovery:

```powershell
mkdir agents\weather_agent
# Create __init__.py with different instructions
devui ./agents --port 8080  # CLI discovers both agents
```

### Option B: Explore Azure AI Foundry Models
Modify `model_deployment_name` to try different models:
- `gpt-4o-mini` (faster, cheaper)
- `gpt-4o` (more capable)
- `gpt-4` (previous generation)

### Option C: Add Function Tools
Enhance your agent with function calling capabilities (see `/agents/tools/` samples in repo).

---

## Configuration Reference

### Azure AI Foundry Endpoint Format
```
https://<project-name>.services.ai.azure.com/api/projects/<project-id>
```

**Your configuration**:
- Project Name: `agents-foundry`
- Project ID: `agents-project`
- Full Endpoint: `https://agents-foundry.services.ai.azure.com/api/projects/agents-project`

### DevUI Launch Options

#### Programmatic (single-file samples)
```python
from agent_framework.devui import serve
serve(entities=[agent], port=8080, auto_open=True)
```

#### CLI (multi-agent projects)
```powershell
devui ./agents --port 8080 --tracing framework
```

**CLI Flags**:
- `--port 8080`: Specify HTTP port (default: 8080)
- `--tracing framework`: Show agent telemetry in console
- `--tracing workflow`: Show workflow telemetry
- `--tracing all`: Show all telemetry

### Environment Variables (Optional)
Create `.env` file in agent directory for configuration:

```env
AZURE_ENDPOINT=https://agents-foundry.services.ai.azure.com/api/projects/agents-project
MODEL_NAME=gpt-5
```

Then update `__init__.py`:
```python
import os
agent = AzureAIAgentClient(
    project_endpoint=os.getenv("AZURE_ENDPOINT"),
    model_deployment_name=os.getenv("MODEL_NAME"),
    async_credential=credential
)
```

---

## Troubleshooting

### Error: "Azure CLI session expired"
**Symptom**: Authentication error when agent starts  
**Solution**: Run `az login` and complete browser authentication  
**Prevention**: Azure CLI sessions expire after ~90 days

### Error: "Port 8080 already in use"
**Symptom**: DevUI fails to start  
**Solution**: Stop other process on port 8080 OR use different port:
```python
serve(entities=[agent], port=8081, auto_open=True)
```

### Error: "Model 'gpt-5' not found"
**Symptom**: Agent creation or first message fails  
**Solution**: Verify model exists in Azure AI Foundry project:
```powershell
az ml model list --resource-group <rg> --workspace-name <workspace>
```
Alternative: Change `model_deployment_name` to an available model

### Error: Network timeout (30 seconds)
**Symptom**: Agent hangs then fails with timeout  
**Solution**: Check network connection and Azure AI Foundry endpoint accessibility  
**Distinction**: Network errors differ from auth errors (auth fails immediately)

### Browser doesn't open automatically
**Symptom**: DevUI starts but browser doesn't open  
**Solution**: Manually navigate to http://localhost:8080 in your browser  
**Note**: `auto_open=True` requires default browser to be configured

---

## Key Concepts Learned

### Constitution Principles Applied

#### Principle VIII: Linear Code Over Abstraction
✅ Single-file agent (<100 lines)  
✅ Top-to-bottom readable  
✅ NO helper classes, base classes, or abstractions  
✅ Raw SDK patterns exposed

#### Principle IV: Dev UI Testing as Continuous Validation
✅ DevUI is primary testing interface  
✅ No deployment required (Teams, Copilot)  
✅ Interactive testing with immediate feedback

#### Principle V: Observability and Telemetry
✅ OpenTelemetry enabled by default  
✅ LLM token usage visible  
✅ Request duration tracked

#### Principle VII: Experimentation Over Premature Optimization
✅ Hardcoded configuration initially  
✅ Simple "Hello World" example  
✅ Clarity over production patterns

---

## Documentation Links

- **DevUI Package**: https://pypi.org/project/agent-framework-devui/
- **Agent Framework Docs**: https://learn.microsoft.com/en-us/agent-framework/
- **Azure AI Foundry**: https://learn.microsoft.com/en-us/azure/ai-services/
- **Azure Identity SDK**: https://learn.microsoft.com/en-us/python/api/azure-identity/

---

## Support

**Time to complete**: If you exceeded 10 minutes, review these common issues:
1. Azure CLI not authenticated → Run `az login` first
2. Python version incorrect → Requires 3.9-3.11
3. Network access blocked → Check firewall/proxy settings
4. Model name incorrect → Verify in Azure AI Foundry portal

**Feedback**: This is a learning kit feature. Submit issues to the repo if setup failed.
