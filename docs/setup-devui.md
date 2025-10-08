# DevUI Setup Guide

**Purpose**: Install and configure DevUI for testing Microsoft Agent Framework agents locally

**Audience**: Developers learning the Microsoft Agent Framework

**Time to Complete**: < 10 minutes

---

## Prerequisites

Before installing DevUI, ensure you have:

1. **Python 3.9-3.11** installed
   ```powershell
   python --version
   # Should show: Python 3.9.x, 3.10.x, or 3.11.x
   ```

2. **Azure CLI** installed and authenticated
   ```powershell
   az --version
   az login
   az account show  # Verify authentication
   ```

3. **pip** package manager (included with Python)
   ```powershell
   pip --version
   ```

---

## Installation

### Step 1: Install DevUI Package

Install the pre-release version of DevUI from PyPI:

```powershell
pip install agent-framework-devui --pre
```

**Expected Output**:
```
Collecting agent-framework-devui
  Downloading agent_framework_devui-1.0.0b251007-py3-none-any.whl
...
Successfully installed agent-framework-devui-1.0.0b251007
```

### Step 2: Verify Installation

Verify the package installed correctly:

```powershell
python -c "import agent_framework.devui; print('DevUI installed successfully!')"
```

**Expected Output**:
```
DevUI installed successfully!
```

---

## First Run

### Option A: CLI Discovery (Recommended for Multi-Agent Projects)

Use the DevUI CLI to discover and run all agents in a directory:

```powershell
# From repository root
devui ./agents --port 8080 --tracing
```

**What This Does**:
- Discovers all agents in `./agents/` directory (looks for `__init__.py` exports)
- Launches web UI at http://localhost:8080
- Enables telemetry tracing (shows token counts, timing in console)

**Expected Output**:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8080
```

Your browser should automatically open to http://localhost:8080 with the DevUI interface.

**Note**: If the `devui` command isn't found, see [Troubleshooting](#issue-devui-command-not-found) below for PATH configuration or use programmatic launch (Option B).

### Option B: Programmatic Launch (Single-Agent Testing)

For quick testing of a single agent, use programmatic launch:

```python
# File: run_my_agent.py
from agent_framework.devui import serve
from agents.hello_agent import agent

print("🚀 Starting agent with DevUI...")
serve(entities=[agent], auto_open=True)
```

Run it:
```powershell
python run_my_agent.py
```

---

## Using DevUI

### Web Interface

Once DevUI launches, you'll see:

1. **Sidebar**: List of discovered agents/workflows
2. **Chat Interface**: Message input and conversation history
3. **Console Output**: Telemetry events and logs (in terminal window)

### Sending Messages

1. Select an agent from the sidebar (e.g., "AzureOpenAIChatCompletionAgent")
2. Type a message in the input box: "Hello, how are you?"
3. Press Enter or click Send
4. Response appears within 5 seconds

### Viewing Telemetry

Telemetry events appear in the terminal where you launched DevUI:

```
INFO:     Agent: AzureOpenAIChatCompletionAgent
INFO:     Event: chat
INFO:     Model: gpt-5
INFO:     Tokens: prompt=10, completion=25, total=35
INFO:     Duration: 1234ms
INFO:     Status: success
```

---

## Configuration

### Port Configuration

Change the default port (8080) if it's already in use:

```powershell
devui ./agents --port 8081 --tracing
```

### Tracing

The `--tracing` flag enables OpenTelemetry tracing for all Agent Framework operations:

```powershell
# With tracing (shows telemetry in console)
devui ./agents --port 8080 --tracing

# Without tracing (minimal console output)
devui ./agents --port 8080
```

**Note**: The `--tracing` flag is a boolean (on/off). There are no tracing levels in the current version (1.0.0b251007).

---

## Troubleshooting

### Issue: `devui` Command Not Found

**Problem**: Running `devui ./agents` results in:
```
devui : The term 'devui' is not recognized...
```

**Root Cause**: The `devui.exe` executable is installed in Python's Scripts directory, which may not be in your PATH.

**Solutions**:

#### Option 1: Add Scripts Directory to PATH (Windows - Recommended)

Find your Python Scripts directory:
```powershell
python -c "import site; print(site.USER_BASE + '\Scripts')"
# Example output: C:\Users\YourName\AppData\Roaming\Python\Python313\Scripts
```

Add to PATH permanently:
```powershell
$scriptsPath = python -c "import site; print(site.USER_BASE + '\Scripts')"
[Environment]::SetEnvironmentVariable("Path", $env:PATH + ";$scriptsPath", [EnvironmentVariableTarget]::User)
```

**Restart PowerShell** for changes to take effect. Then you can use:
```powershell
devui ./agents --port 8080 --tracing
```

#### Option 2: Use Full Path

```powershell
& "C:\Users\YourName\AppData\Roaming\Python\Python313\Scripts\devui.exe" ./agents --port 8080 --tracing
```

### Issue: Port Already in Use

**Problem**: DevUI fails to start with:
```
ERROR:    [Errno 10048] error while attempting to bind on address ('127.0.0.1', 8080)
```

**Solution**: Use a different port:
```powershell
devui ./agents --port 8081 --tracing
```

### Issue: No Agents Discovered

**Problem**: DevUI starts but shows "No entities discovered" in the sidebar.

**Root Cause**: Agents are not structured correctly for DevUI discovery.

**Solution**: Ensure each agent follows the two-file pattern:

```
agents/
├── my_agent/
│   ├── __init__.py      # MUST export: from .agent import agent; __all__ = ["agent"]
│   ├── agent.py         # Implementation with module-level agent variable
│   └── README.md
```

**Required in `__init__.py`**:
```python
from .agent import agent
__all__ = ["agent"]
```

**Required in `agent.py`**:
```python
# Agent must be created at MODULE LEVEL (not inside functions)
agent = AzureAIAgentClient(...).create_agent(...)
```

### Issue: Package Installation Fails

**Problem**: `pip install agent-framework-devui --pre` fails with dependency errors.

**Solution 1**: Upgrade pip first:
```powershell
python -m pip install --upgrade pip
pip install agent-framework-devui --pre
```

**Solution 2**: Check Python version (must be 3.9-3.11):
```powershell
python --version
```

If you have Python 3.12+, use a virtual environment with Python 3.11:
```powershell
# Install Python 3.11 if needed, then:
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install agent-framework-devui --pre
```

### Issue: Azure CLI Authentication Errors

**Problem**: Agent fails with authentication error when using DevUI.

**Solution**: Verify Azure CLI is authenticated:
```powershell
az account show
# If this fails, run:
az login
```

Test credential access:
```powershell
az account get-access-token --resource https://management.azure.com/
```

---

## Next Steps

After successfully installing and running DevUI:

1. **Create Your First Agent**: Follow [Azure Open AI Chat Completion Agent Tutorial](../agents/hello_agent/README.md)
2. **Configure Azure AI Foundry**: See [Azure AI Foundry Configuration Guide](./azure-ai-foundry.md)
3. **Understand Telemetry**: Read [Telemetry Guide](./telemetry-guide.md)
4. **Explore Samples**: Browse `agents/` directory for learning samples

---

## Reference

### DevUI CLI Commands

```powershell
# Basic usage
devui ./agents

# With custom port
devui ./agents --port 8081

# With tracing enabled
devui ./agents --tracing

# Full command (all options)
devui ./agents --port 8080 --tracing
```

### Programmatic API

```python
from agent_framework.devui import serve

# Launch with single agent
serve(entities=[agent], auto_open=True)

# Launch with multiple agents
serve(entities=[agent1, agent2, workflow1], auto_open=True)

# Custom port
serve(entities=[agent], port=8081, auto_open=True)
```

### Directory Structure for CLI Discovery

```
agents/
├── agent1/
│   ├── __init__.py      # Export: from .agent import agent
│   ├── agent.py         # Module-level agent variable
│   ├── .env             # Optional: agent-specific config
│   └── README.md
├── agent2/
│   ├── __init__.py
│   ├── agent.py
│   └── README.md
└── .env                 # Shared config for all agents
```

---

## Additional Resources

- [Microsoft Agent Framework Documentation](https://learn.microsoft.com/en-us/agent-framework/)
- [DevUI PyPI Package](https://pypi.org/project/agent-framework-devui/)
- [Azure CLI Installation](https://aka.ms/azure-cli)
- [Python Downloads](https://www.python.org/downloads/)

---

## Support

For issues specific to this learning kit:
- Check existing agent samples in `agents/` directory
- Review README files for working examples
- Verify prerequisites checklist above

For DevUI package issues:
- Check [PyPI page](https://pypi.org/project/agent-framework-devui/) for latest version
- Review official [Microsoft Agent Framework docs](https://learn.microsoft.com/en-us/agent-framework/)
