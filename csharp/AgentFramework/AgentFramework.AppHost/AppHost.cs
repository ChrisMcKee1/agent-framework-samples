var builder = DistributedApplication.CreateBuilder(args);

// Define shared parameters for agent configuration (stored in AppHost appsettings.json or user secrets)
// These parameters are automatically injected as environment variables into dependent projects

// Azure AI Foundry Project configuration (single endpoint for all agents)
// Both AzureOpenAIChatCompletionAgent and AzureFoundryAgent use the same project endpoint with different models
var azureFoundryEndpoint = builder.AddParameter("azure-foundry-endpoint");
var azureChatModel = builder.AddParameter("azure-chat-model");
var azureFoundryModel = builder.AddParameter("azure-foundry-model");

// Add agent services with health checks and configuration injection
// AzureOpenAIChatCompletionAgent: Uses ChatCompletion pattern with azure-chat-model (e.g., gpt-5)
var AzureOpenAIChatCompletionAgent = builder.AddProject<Projects.AgentFramework_AzureOpenAIChatCompletion>("AzureOpenAIChatCompletionAgent")
    .WithHttpHealthCheck("/health")
    .WithEnvironment("AzureAIFoundry__ProjectEndpoint", azureFoundryEndpoint)
    .WithEnvironment("AzureAIFoundry__ModelDeploymentName", azureChatModel)
    // Enable GenAI message content capture for Aspire GenAI visualizer
    .WithEnvironment("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "true");

// AzureFoundryAgent: Uses PersistentAgents pattern with azure-foundry-model (e.g., gpt-4.1)
var azureFoundryAgent = builder.AddProject<Projects.AgentFramework_AzureFoundryAgent>("azurefoundryagent")
    .WithHttpHealthCheck("/health")
    .WithEnvironment("AzureAIFoundry__ProjectEndpoint", azureFoundryEndpoint)
    .WithEnvironment("AzureAIFoundry__ModelDeploymentName", azureFoundryModel)
    // Enable GenAI message content capture for Aspire GenAI visualizer
    .WithEnvironment("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "true");

// Add Web frontend with references to agent services
builder.AddProject<Projects.AgentFramework_Web>("webfrontend")
    .WithExternalHttpEndpoints()
    .WithHttpHealthCheck("/health")
    .WithReference(AzureOpenAIChatCompletionAgent)
    .WithReference(azureFoundryAgent)
    .WaitFor(AzureOpenAIChatCompletionAgent)
    .WaitFor(azureFoundryAgent);

builder.Build().Run();
