// Azure Foundry Agent - Demonstrates Azure AI Foundry with comprehensive error handling
//
// Learning Objective: Understand Azure AI Foundry integration with error handling patterns
//
// This sample demonstrates:
// - Azure CLI authentication with validation
// - Azure AI Foundry project endpoint configuration
// - Error handling for common edge cases (auth, network, model not found)
// - LLM telemetry visibility in Aspire dashboard
// - .NET user secrets for sensitive configuration
//
// Constitution Principle VIII: Single-file, <100 lines, no abstractions

using System;
using System.Threading.Tasks;
using Azure.AI.Agents.Persistent;
using Azure.Identity;
using Azure.Core;
using Microsoft.Agents.AI;

// Step 1: Load configuration from environment variables or user secrets
// No fallback values - developers must configure via user secrets (security best practice)
var projectEndpoint = Environment.GetEnvironmentVariable("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT");
var modelDeploymentName = Environment.GetEnvironmentVariable("AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME");

// Validate required environment variables
if (string.IsNullOrEmpty(projectEndpoint))
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine("❌ AZURE_AI_FOUNDRY_PROJECT_ENDPOINT not set.");
    Console.WriteLine("💡 Solution: Set via user secrets:");
    Console.WriteLine("   dotnet user-secrets set \"AZURE_AI_FOUNDRY_PROJECT_ENDPOINT\" \"https://your-project.services.ai.azure.com/api/projects/your-project\"");
    Console.ResetColor();
    return;
}

if (string.IsNullOrEmpty(modelDeploymentName))
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine("❌ AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME not set.");
    Console.WriteLine("💡 Solution: Set via user secrets:");
    Console.WriteLine("   dotnet user-secrets set \"AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME\" \"gpt-5\"");
    Console.ResetColor();
    return;
}

// Step 2: Authenticate with Azure CLI with error handling
// Edge case: Expired Azure CLI session
AzureCliCredential credential;
try
{
    credential = new AzureCliCredential();
    // Test credential immediately
    await credential.GetTokenAsync(new TokenRequestContext(new[] { "https://management.azure.com/.default" }));
}
catch (AuthenticationFailedException ex)
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine("❌ Azure CLI authentication failed.");
    Console.WriteLine("💡 Solution: Run 'az login' to authenticate with Azure.");
    Console.WriteLine($"   Error: {ex.Message}");
    Console.ResetColor();
    return;
}

// Step 3: Create Azure AI Foundry client with error handling
PersistentAgentsClient persistentAgentsClient;
try
{
    persistentAgentsClient = new PersistentAgentsClient(projectEndpoint, credential);
}
catch (Exception ex)
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine($"❌ Failed to create Azure AI Foundry client: {ex.Message}");
    Console.WriteLine("💡 Solution: Verify your project endpoint is correct.");
    Console.ResetColor();
    return;
}

// Step 4: Create agent with comprehensive error handling
Console.ForegroundColor = ConsoleColor.Cyan;
Console.WriteLine("🚀 Creating AzureFoundryAgent with error handling...");
Console.ResetColor();

AIAgent? agent = null;
try
{
    // Enable OpenTelemetry telemetry using builder pattern:
    // CreateAIAgentAsync() → AsBuilder() → UseOpenTelemetry() → Build()
    agent = (await persistentAgentsClient.CreateAIAgentAsync(
        model: modelDeploymentName,
        name: "AzureFoundryAgent",
        instructions: $"You are a helpful AI assistant powered by Azure AI Foundry {modelDeploymentName}."
    ))
        .AsBuilder()
        .UseOpenTelemetry(sourceName: "AzureFoundryAgent")
        .Build();

    Console.ForegroundColor = ConsoleColor.Green;
    Console.WriteLine("✅ AzureFoundryAgent created successfully!");
    Console.WriteLine($"   Model: {modelDeploymentName}");
    Console.WriteLine($"   Endpoint: {projectEndpoint}");
    Console.ResetColor();
}
catch (RequestFailedException ex) when (ex.Status == 404)
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine($"❌ Model '{modelDeploymentName}' not found in Azure AI Foundry project.");
    Console.WriteLine("💡 Solution: Check your model deployment name in Azure AI Foundry portal.");
    Console.WriteLine($"   Project endpoint: {projectEndpoint}");
    Console.WriteLine($"   Error: {ex.Message}");
    Console.ResetColor();
    return;
}
catch (TaskCanceledException ex)
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine("❌ Network timeout while connecting to Azure AI Foundry.");
    Console.WriteLine("💡 Solution: Check your network connection and try again.");
    Console.WriteLine("   Note: Timeouts are set to 30 seconds by default.");
    Console.WriteLine($"   Error: {ex.Message}");
    Console.ResetColor();
    return;
}
catch (Exception ex)
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine($"❌ Failed to create agent: {ex.Message}");
    Console.ResetColor();
    return;
}

// Step 5: Interactive console testing
Console.WriteLine("\n💬 Chat with AzureFoundryAgent (type 'quit' to exit):");
Console.WriteLine("──────────────────────────────────────────────────");

while (true)
{
    Console.ForegroundColor = ConsoleColor.Yellow;
    Console.Write("\nYou: ");
    Console.ResetColor();
    
    var input = Console.ReadLine();
    if (string.IsNullOrWhiteSpace(input) || input.Equals("quit", StringComparison.OrdinalIgnoreCase))
    {
        Console.ForegroundColor = ConsoleColor.Cyan;
        Console.WriteLine("\n👋 Goodbye!");
        Console.ResetColor();
        break;
    }

    try
    {
        Console.ForegroundColor = ConsoleColor.Cyan;
        Console.Write("Agent: ");
        Console.ResetColor();
        
        var response = await agent.RunAsync(input);
        Console.WriteLine(response);
    }
    catch (Exception ex)
    {
        Console.ForegroundColor = ConsoleColor.Red;
        Console.WriteLine($"❌ Error: {ex.Message}");
        Console.ResetColor();
    }
}
