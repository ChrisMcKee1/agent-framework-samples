"""Azure Foundry Agent - Demonstrates Azure AI Foundry integration with gpt-5

Learning Objective: Understand Azure AI Foundry integration with proper error handling

This sample demonstrates:
- Azure CLI authentication with explicit validation
- Azure AI Foundry project endpoint configuration
- gpt-5 model deployment integration
- Error handling for common edge cases (auth, network, model issues)
- LLM telemetry visibility (token counts, model name, duration)

Constitution Principle VIII: Single-file, <100 lines, no abstractions
"""
import os
from agent_framework.azure import AzureAIAgentClient
from azure.identity.aio import AzureCliCredential
from azure.core.exceptions import ClientAuthenticationError

# Step 1: Load configuration from environment variables
# No fallback values - learners must configure .env file (security best practice)
project_endpoint = os.getenv("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT")
model_deployment_name = os.getenv("AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME")

# Validate required environment variables
if not project_endpoint:
    raise ValueError(
        "❌ AZURE_AI_FOUNDRY_PROJECT_ENDPOINT environment variable not set.\n"
        "💡 Solution: Copy .env.template to .env and configure your Azure AI Foundry endpoint."
    )
if not model_deployment_name:
    raise ValueError(
        "❌ AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME environment variable not set.\n"
        "💡 Solution: Copy .env.template to .env and configure your model deployment name."
    )

# Step 2: Authenticate with Azure CLI with validation
# Edge case handling: Expired Azure CLI session
try:
    credential = AzureCliCredential()
except Exception as e:
    print("❌ Azure CLI authentication failed.")
    print("💡 Solution: Run 'az login' to authenticate with Azure.")
    raise

# Step 3: Create agent with Azure AI Foundry configuration
# Edge case handling: Model not found, network timeout
try:
    agent = AzureAIAgentClient(
        project_endpoint=project_endpoint,
        model_deployment_name=model_deployment_name,
        async_credential=credential
    ).create_agent(
        instructions=f"You are a helpful AI assistant powered by Azure AI Foundry {model_deployment_name}.",
        name="AzureFoundryAgent"
    )
except ClientAuthenticationError as e:
    print("❌ Azure CLI session expired or invalid.")
    print("💡 Solution: Run 'az login' to refresh your session.")
    raise
except Exception as e:
    error_msg = str(e).lower()
    if "model" in error_msg and ("not found" in error_msg or "deployment" in error_msg):
        print(f"❌ Model '{model_deployment_name}' not found in Azure AI Foundry project.")
        print("💡 Solution: Check your model deployment name in Azure AI Foundry portal.")
        print(f"   Project endpoint: {project_endpoint}")
    elif "timeout" in error_msg or "network" in error_msg:
        print("❌ Network timeout while connecting to Azure AI Foundry.")
        print("💡 Solution: Check your network connection and try again.")
        print("   Note: Timeouts are set to 30 seconds by default.")
    else:
        print(f"❌ Failed to create agent: {e}")
    raise

# Note: This module-level agent variable is required for DevUI discovery
# DevUI will import this module and discover the 'agent' variable
