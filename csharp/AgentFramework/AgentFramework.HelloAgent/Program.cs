using Azure.AI.OpenAI;
using Azure.AI.Projects;
using Azure.Identity;
using Microsoft.Agents.AI;
using Microsoft.Extensions.AI;
using OpenAI;

var builder = WebApplication.CreateBuilder(args);

// Add Aspire ServiceDefaults (health checks, OpenTelemetry, service discovery)
builder.AddServiceDefaults();

// Add OpenAPI for API documentation
builder.Services.AddOpenApi();

// Register AIAgent as singleton (created once at startup)
// Using Azure AI Foundry Project with ChatCompletion pattern via ChatClientAgent
builder.Services.AddSingleton<AIAgent>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var projectEndpoint = config["AzureAIFoundry:ProjectEndpoint"];
    var modelDeploymentName = config["AzureAIFoundry:ModelDeploymentName"];
    
    if (string.IsNullOrEmpty(projectEndpoint))
    {
        throw new InvalidOperationException(
            "❌ AzureAIFoundry:ProjectEndpoint not configured.\n" +
            "💡 Solution: Set via Aspire parameter 'azure-foundry-endpoint'");
    }
    
    if (string.IsNullOrEmpty(modelDeploymentName))
    {
        throw new InvalidOperationException(
            "❌ AzureAIFoundry:ModelDeploymentName not configured.\n" +
            "💡 Solution: Set via Aspire parameter 'azure-chat-model'");
    }
    
    // Create Azure AI Projects client → Get AzureOpenAI client → Get chat client → Convert to IChatClient
    // This enables proper telemetry via Microsoft.Extensions.AI abstractions
    var projectClient = new AIProjectClient(new Uri(projectEndpoint), new DefaultAzureCredential());
    var azureOpenAIClient = (AzureOpenAIClient)projectClient.GetOpenAIClient(connectionName: null, apiVersion: null);
    var chatClient = azureOpenAIClient.GetChatClient(modelDeploymentName);
    
    // Convert to IChatClient for telemetry support, then create ChatClientAgent
    IChatClient iChatClient = chatClient.AsIChatClient();
    
    return new ChatClientAgent(
        iChatClient,
        instructions: "You are a helpful assistant that explains concepts clearly.",
        name: "HelloAgent");
});

var app = builder.Build();

// Map Aspire default endpoints (/health, /alive)
app.MapDefaultEndpoints();

// Configure the HTTP request pipeline
if (app.Environment.IsDevelopment())
{
    app.MapOpenApi();
}

// Agent endpoint: POST /chat - inject agent from DI container
app.MapPost("/chat", async (ChatRequest request, AIAgent agent) =>
{
    try
    {
        // Run agent (agent instance is reused across requests - no re-creation overhead)
        // Note: Telemetry is automatically emitted via ServiceDefaults configuration of
        // Microsoft.Agents.AI and Microsoft.Extensions.AI activity sources
        var response = await agent.RunAsync(request.Message);
        return Results.Ok(new ChatResponse { Response = response.Text });
    }
    catch (Exception ex)
    {
        return Results.Problem(
            detail: $"Agent error: {ex.Message}",
            statusCode: 500);
    }
})
.WithName("Chat")
.WithOpenApi();

app.Run();

// Request/Response models
record ChatRequest(string Message);
record ChatResponse { public string Response { get; init; } = string.Empty; }
