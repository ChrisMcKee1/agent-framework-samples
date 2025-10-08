"""Hello Agent - Basic DevUI testing with minimal configuration

Learning Objective: Understand basic agent creation and DevUI testing workflow

This sample demonstrates:
- Azure CLI authentication (AzureCliCredential from aio)
- Azure AI Foundry agent creation with environment variables
- DevUI CLI discovery pattern with automatic .env loading
- Basic telemetry visibility (token counts, timing)

Constitution Principle VIII: Single-file, <100 lines, no abstractions
"""
import os
from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential

# Step 1: Load configuration from environment variables
# DevUI automatically loads .env files from agent directory or parent entities directory
# No manual loading needed - just use os.getenv() with fallback values
project_endpoint = os.getenv(
    "AZURE_AI_FOUNDRY_PROJECT_ENDPOINT",
    "https://agents-foundry.services.ai.azure.com/api/projects/agents-project"  # fallback
)
model_deployment_name = os.getenv(
    "AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME",
    "gpt-5"  # fallback
)

# Step 2: Authenticate with Azure CLI (uses existing 'az login' session)
# NO API keys needed - leverages existing Azure CLI authentication
# Note: Using async version from azure.identity.aio
credential = AzureCliCredential()

# Step 3: Create agent with configuration from environment
# DevUI will discover this agent via __init__.py export
agent = AzureAIAgentClient(
    project_endpoint=project_endpoint,
    model_deployment_name=model_deployment_name,
    async_credential=credential  # Note: async_credential parameter
).create_agent(
    instructions="You are a helpful assistant that explains concepts clearly.",
    name="HelloAgent"
)
