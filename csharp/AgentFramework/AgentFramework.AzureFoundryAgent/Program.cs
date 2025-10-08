using Azure;
using Azure.AI.Agents.Persistent;
using Azure.Core;
using Azure.Identity;
using Microsoft.Agents.AI;

var builder = WebApplication.CreateBuilder(args);

// Add Aspire ServiceDefaults (health checks, OpenTelemetry, service discovery)
builder.AddServiceDefaults();

// Add OpenAPI for API documentation
builder.Services.AddOpenApi();

// Register PersistentAgentsClient as singleton (created once, reused for lifetime of app)
builder.Services.AddSingleton<PersistentAgentsClient>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var projectEndpoint = config["AzureAIFoundry:ProjectEndpoint"];
    
    if (string.IsNullOrEmpty(projectEndpoint))
    {
        throw new InvalidOperationException(
            "❌ AzureAIFoundry:ProjectEndpoint not configured.\n" +
            "💡 Solution: Set via user secrets:\n" +
            "   dotnet user-secrets set \"AzureAIFoundry:ProjectEndpoint\" \"YOUR_ENDPOINT\"");
    }
    
    // Validate Azure CLI authentication at startup
    var credential = new AzureCliCredential();
    try
    {
        // Test credential synchronously at startup
        credential.GetToken(new TokenRequestContext(new[] { "https://management.azure.com/.default" }));
    }
    catch (AuthenticationFailedException ex)
    {
        throw new InvalidOperationException(
            $"❌ Azure CLI authentication failed: {ex.Message}\n" +
            "💡 Solution: Run 'az login' to authenticate with Azure CLI.", ex);
    }
    
    return new PersistentAgentsClient(projectEndpoint, credential);
});

// Register AIAgent as singleton (created once at startup)
builder.Services.AddSingleton<AIAgent>(sp =>
{
    var config = sp.GetRequiredService<IConfiguration>();
    var client = sp.GetRequiredService<PersistentAgentsClient>();
    var modelDeploymentName = config["AzureAIFoundry:ModelDeploymentName"];
    
    if (string.IsNullOrEmpty(modelDeploymentName))
    {
        throw new InvalidOperationException(
            "❌ AzureAIFoundry:ModelDeploymentName not configured.\n" +
            "💡 Solution: Set via user secrets:\n" +
            "   dotnet user-secrets set \"AzureAIFoundry:ModelDeploymentName\" \"gpt-4o-mini\"");
    }
    
    try
    {
        // Create agent at startup - ServiceDefaults already configures OpenTelemetry with activity sources
        // Note: Using GetAwaiter().GetResult() for synchronous DI resolution (safer than .Result)
        return client.CreateAIAgentAsync(
            model: modelDeploymentName,
            name: "AzureFoundryAgent",
            instructions: $"You are a helpful AI assistant powered by Azure AI Foundry {modelDeploymentName}.")
            .GetAwaiter().GetResult();
    }
    catch (RequestFailedException ex) when (ex.Status == 404)
    {
        throw new InvalidOperationException(
            $"❌ Model '{modelDeploymentName}' not found in Azure AI Foundry.\n" +
            "💡 Solution: Check your model deployment name in Azure AI Foundry portal.", ex);
    }
    catch (TaskCanceledException ex)
    {
        throw new InvalidOperationException(
            "❌ Network timeout connecting to Azure AI Foundry.\n" +
            "💡 Solution: Check your network connection and project endpoint.", ex);
    }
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
    catch (RequestFailedException ex) when (ex.Status == 429)
    {
        return Results.Problem(
            detail: "Rate limit exceeded. Please try again later.",
            statusCode: 429);
    }
    catch (TaskCanceledException)
    {
        return Results.Problem(
            detail: "Request timeout. The agent took too long to respond.",
            statusCode: 504);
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
