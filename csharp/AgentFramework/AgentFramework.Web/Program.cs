using AgentFramework.Web;
using AgentFramework.Web.Components;
using MudBlazor.Services;
using Blazored.LocalStorage;
using Polly;
using Polly.Extensions.Http;

var builder = WebApplication.CreateBuilder(args);

// Add service defaults & Aspire client integrations.
builder.AddServiceDefaults();

// Add services to the container.
builder.Services.AddRazorComponents()
    .AddInteractiveServerComponents();

builder.Services.AddOutputCache();

// Add MudBlazor services
builder.Services.AddMudServices();

// Add Blazored LocalStorage for theme persistence
builder.Services.AddBlazoredLocalStorage();

// Configure HttpClient for AzureOpenAIChatCompletionAgent with Aspire service discovery and Polly retry
// Extended timeout (60s) to allow for agent initialization and LLM cold start on first request
builder.Services.AddHttpClient("AzureOpenAIChatCompletionAgent", client =>
{
    client.BaseAddress = new("https+http://AzureOpenAIChatCompletionAgent");
    client.Timeout = TimeSpan.FromSeconds(60);
})
.AddPolicyHandler(GetRetryPolicy());

// Configure HttpClient for AzureFoundryAgent with Aspire service discovery and Polly retry
// Extended timeout (60s) to allow for agent initialization and LLM cold start on first request
builder.Services.AddHttpClient("AzureFoundryAgent", client =>
{
    client.BaseAddress = new("https+http://azurefoundryagent");
    client.Timeout = TimeSpan.FromSeconds(60);
})
.AddPolicyHandler(GetRetryPolicy());

var app = builder.Build();

if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Error", createScopeForErrors: true);
    // The default HSTS value is 30 days. You may want to change this for production scenarios, see https://aka.ms/aspnetcore-hsts.
    app.UseHsts();
}

app.UseHttpsRedirection();

app.UseAntiforgery();

app.UseOutputCache();

app.MapStaticAssets();

app.MapRazorComponents<App>()
    .AddInteractiveServerRenderMode();

app.MapDefaultEndpoints();

app.Run();

// Polly retry policy for agent HTTP clients
// Retries 3 times with exponential backoff + jitter for 429 (rate limit) and 5xx errors
static IAsyncPolicy<HttpResponseMessage> GetRetryPolicy()
{
    return HttpPolicyExtensions
        .HandleTransientHttpError()
        .OrResult(msg => msg.StatusCode == System.Net.HttpStatusCode.TooManyRequests)
        .WaitAndRetryAsync(
            retryCount: 3,
            sleepDurationProvider: retryAttempt => TimeSpan.FromSeconds(Math.Pow(2, retryAttempt))
                + TimeSpan.FromMilliseconds(Random.Shared.Next(0, 1000)), // Jitter
            onRetry: (outcome, timespan, retryAttempt, context) =>
            {
                Console.WriteLine($"🔄 Retry {retryAttempt} after {timespan.TotalSeconds:F1}s due to {outcome.Result?.StatusCode}");
            });
}
