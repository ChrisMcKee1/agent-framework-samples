// Azure Open AI Chat Completion Agent - Basic agent testing with Azure AI Foundry
//
// Learning Objective: Understand basic agent creation and Azure AI Foundry integration
//
// This sample demonstrates:
// - Azure CLI authentication (AzureCliCredential)
// - Azure AI Foundry agent creation with environment variables
// - Interactive console testing (C# doesn't have DevUI package)
// - Basic telemetry visibility in Aspire dashboard
//
// Constitution Principle VIII: Single-file, <100 lines, no abstractions

using System;
using System.Threading.Tasks;
using Azure.AI.Agents.Persistent;
using Azure.Identity;
using Microsoft.Agents.AI;

// Step 1: Load configuration from environment variables
// No fallback values - developers must configure environment (security best practice)
var projectEndpoint = Environment.GetEnvironmentVariable("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT");
var modelDeploymentName = Environment.GetEnvironmentVariable("AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME");

// Validate required environment variables
if (string.IsNullOrEmpty(projectEndpoint))
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine("❌ AZURE_AI_FOUNDRY_PROJECT_ENDPOINT environment variable not set.");
    Console.WriteLine("💡 Solution: Copy .env.template to .env and configure your Azure AI Foundry endpoint.");
    Console.ResetColor();
    return;
}

if (string.IsNullOrEmpty(modelDeploymentName))
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.WriteLine("❌ AZURE_AI_FOUNDRY_MODEL_DEPLOYMENT_NAME environment variable not set.");
    Console.WriteLine("💡 Solution: Copy .env.template to .env and configure your model deployment name.");
    Console.ResetColor();
    return;
}

// Step 2: Authenticate with Azure CLI (uses existing 'az login' session)
// NO API keys needed - leverages existing Azure CLI authentication
var credential = new AzureCliCredential();

// Step 3: Create Azure AI Foundry persistent agents client
var persistentAgentsClient = new PersistentAgentsClient(projectEndpoint, credential);

// Step 4: Create agent with configuration from environment
// Azure AI Foundry uses persistent agents (stored in service)
Console.ForegroundColor = ConsoleColor.Cyan;
Console.WriteLine("🚀 Creating AzureOpenAIChatCompletionAgent with Azure AI Foundry...");
Console.ResetColor();

// Enable OpenTelemetry telemetry using builder pattern:
// CreateAIAgentAsync() → AsBuilder() → UseOpenTelemetry() → Build()
var agent = (await persistentAgentsClient.CreateAIAgentAsync(
    model: modelDeploymentName,
    name: "AzureOpenAIChatCompletionAgent",
    instructions: "You are a helpful assistant that explains concepts clearly."
))
    .AsBuilder()
    .UseOpenTelemetry(sourceName: "AzureOpenAIChatCompletionAgent")
    .Build();

Console.ForegroundColor = ConsoleColor.Green;
Console.WriteLine("✅ AzureOpenAIChatCompletionAgent created successfully!");
Console.WriteLine($"   Model: {modelDeploymentName}");
Console.WriteLine($"   Endpoint: {projectEndpoint}");
Console.ResetColor();

// Step 5: Interactive console testing
Console.WriteLine("\n💬 Chat with AzureOpenAIChatCompletionAgent (type 'quit' to exit):");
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
        
        // Run agent and get response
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
