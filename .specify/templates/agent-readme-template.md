# {AGENT_NAME}

**Learning Objective**: {ONE_SENTENCE_OBJECTIVE}

---

## What You'll Learn

{BULLET_LIST_OF_CONCEPTS}

---

## Prerequisites

- Python 3.9-3.11 installed
- Azure CLI installed and authenticated (`az login` completed)
- agent-framework-devui installed (`pip install agent-framework-devui --pre`)

---

## Quick Start

```bash
# Run the agent
python agents/{agent_folder}/__init__.py

# DevUI will open at http://localhost:8080
```

---

## Code Walkthrough

**File**: `agents/{agent_folder}/__init__.py`

### Key Components

1. **Azure CLI Credential** (lines X-Y)
   ```python
   {CODE_SNIPPET_1}
   ```
   **Why**: {EXPLANATION_1}

2. **Agent Creation** (lines X-Y)
   ```python
   {CODE_SNIPPET_2}
   ```
   **Why**: {EXPLANATION_2}

3. **DevUI Launch** (lines X-Y)
   ```python
   {CODE_SNIPPET_3}
   ```
   **Why**: {EXPLANATION_3}

---

## Try It Yourself

1. **Modify the instructions**: Change the agent's system message in `instructions=...`
2. **Send a test message**: In DevUI, type a message and observe the response
3. **View telemetry**: Check the console output for token counts and request duration

---

## Expected Output

**Console**:
```
{EXPECTED_CONSOLE_OUTPUT}
```

**DevUI**:
- Agent appears in sidebar with name "{AGENT_NAME}"
- Message input is enabled
- Response appears within 5 seconds

---

## Troubleshooting

### "Azure CLI session expired"
**Solution**: Run `az login` in a terminal

### "ModuleNotFoundError: No module named 'agent_framework.devui'"
**Solution**: Install DevUI with `pip install agent-framework-devui --pre`

### "Connection timeout"
**Solution**: Check internet connection and Azure AI Foundry endpoint reachability

---

## Next Steps

{LINKS_TO_RELATED_AGENTS_OR_GUIDES}

---

## Constitution Compliance

**Principle VIII**: This agent is a single file (<100 lines) with no abstractions. All SDK code is visible top-to-bottom for learning clarity.
