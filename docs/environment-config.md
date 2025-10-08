# Environment Configuration Guide

This repository follows Python best practices for environment variable management.

## Quick Start

1. **Copy the template**:
   ```bash
   cp .env.template .env
   ```

2. **Edit with your values**:
   ```bash
   # Open .env and replace placeholders
   AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=https://your-actual-project.services.ai.azure.com/api/projects/your-project-id
   AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-5
   ```

3. **Authenticate with Azure CLI**:
   ```bash
   az login
   ```

4. **Run agents**:
   ```bash
   devui ./agents --port 8080 --tracing
   ```

## File Structure

```
.env.template          # Root-level template (commit to git)
.env                   # Your actual config (NEVER commit - in .gitignore)

agents/
├── hello_agent/
│   ├── .env.template  # Agent-specific template (commit to git)
│   └── .env           # Agent-specific config (NEVER commit - in .gitignore)
```

## Configuration Hierarchy

DevUI loads environment variables in this order (later values override earlier):

1. **Root `.env`** - Shared configuration for all agents
2. **Agent-specific `.env`** - Overrides for individual agents
3. **Environment variables** - System/shell environment variables

## Security Notes

- ✅ **DO commit**: `.env.template` files (safe placeholders)
- ❌ **NEVER commit**: `.env` files (contain real credentials)
- ✅ **DO use**: `AzureCliCredential` (no API keys in files)
- ✅ **DO run**: `az login` before starting agents

## Getting Your Azure AI Foundry Details

### Project Endpoint
1. Go to [Azure AI Foundry](https://ai.azure.com/)
2. Select your project
3. Navigate to **Overview** or **Settings**
4. Copy the **Project Endpoint** (format: `https://<project>.services.ai.azure.com/api/projects/<project-id>`)

### Model Deployment Name
1. In your Azure AI Foundry project, go to **Deployments**
2. Find the model you deployed (e.g., `gpt-5`, `gpt-4o-mini`)
3. Copy the **Deployment Name** (exact string shown in the portal)

## Example Configuration

### Minimal (Azure Open AI Chat Completion Agent)
```env
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=https://agents-foundry.services.ai.azure.com/api/projects/agents-project
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-5
```

### With OpenTelemetry (Advanced)
```env
AZURE_AI_FOUNDRY_PROJECT_ENDPOINT=https://agents-foundry.services.ai.azure.com/api/projects/agents-project
AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-5
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
OTEL_SERVICE_NAME=my-agent
```

## Troubleshooting

### "Environment variable not loaded"
- Verify `.env` file exists in the correct location
- Check file permissions (must be readable)
- Ensure no typos in variable names
- Restart DevUI after changing `.env`

### "Azure CLI not authenticated"
```bash
az login
az account show  # Verify authentication
```

### "Model not found"
- Verify `AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME` matches portal exactly
- Check model is deployed and active
- Confirm you have permissions to access the model

## See Also

- [DevUI Setup Guide](docs/setup-devui.md)
- [Azure AI Foundry Configuration](docs/azure-ai-foundry.md)
- [Agent Samples](agents/)
