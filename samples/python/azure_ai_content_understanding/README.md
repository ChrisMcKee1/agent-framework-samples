# Azure AI Content Understanding Multi-Step Workflow

# Azure AI Content Understanding + Agent Framework Workflows

## Overview

Extract structured data from invoices using **Azure AI Content Understanding** (zero-shot GenAI extraction) orchestrated through **Microsoft Agent Framework Workflows** (type-safe multi-step execution). Test locally with **DevUI** before deployment.

### What You'll Build

A 4-step workflow demonstrating how GenAI document processing integrates with deterministic orchestration—a common enterprise pattern for intelligent document processing (IDP) pipelines.

```mermaid
flowchart LR
    A[📁 Discover<br/>Files] -->|List&lt;Path&gt;| B[📋 Create<br/>Analyzer]
    B -->|analyzer_id| C[🔍 Process<br/>Files]
    C -->|results| D[💾 Save<br/>Results]
    
    style A fill:#e1f5ff
    style B fill:#e1f5ff
    style C fill:#e1f5ff
    style D fill:#c8e6c9
```

### Why This Matters

**Content Understanding vs. Document Intelligence**: Content Understanding handles **high-variation documents** (invoices from 100+ vendors), **inferred fields** (tax calculated from line items), and **reasoning** (validate invoice matches contract). Document Intelligence excels at **low-latency, consistent extraction** from standardized forms.

**Workflows vs. Agents**: Workflows provide **explicit control flow** (predictable, testable, observable). Agents provide **dynamic reasoning** (LLM decides next steps). Combine both for production-ready IDP: deterministic orchestration + AI validation/routing.

## Learning Objectives

### 1. Azure AI Content Understanding

**What it is**: Generative AI service that extracts structured data from unstructured content (documents, images, audio, video) using zero-shot prompting—no training or labeling required.

**When to use**:
- **High-variation documents**: Invoices from multiple vendors with different formats
- **Inferred fields**: Extract data not explicitly present (e.g., calculate total tax from line items)
- **Complex reasoning**: Multi-step validation (e.g., "Does invoice match contract terms?")
- **Multi-file processing**: Analyze multiple documents together with cross-referencing

**Key capabilities**:
- **Zero-shot extraction**: Define schema, no training data needed
- **Confidence scores**: 0-1 scores for automation vs. human review
- **Grounding**: Points to source locations in document
- **Multimodal**: PDFs, images (JPG, PNG), audio, video

**vs. Document Intelligence**: Content Understanding generalizes across document variations and supports reasoning. Document Intelligence provides lower latency and consistency for standardized forms. Microsoft recommends: "Start with Document Intelligence for well-defined forms if you need low latency. Move to Content Understanding for reasoning, multi-format content, or complex business logic."

### 2. Microsoft Agent Framework Workflows

**What it is**: Type-safe orchestration framework for building multi-step automation that mixes deterministic operations (API calls, file I/O) with AI agents (reasoning, classification, enrichment).

**When to use**:
- **Multi-step business processes**: Document intake → validation → routing → approval
- **Mix deterministic + AI**: File scanning (deterministic) → quality checks (AI agent)
- **Observable automation**: Need tracing, checkpoints, human-in-the-loop
- **Testable pipelines**: Test complex workflows locally before production deployment

**Key concepts**:
- **Executors**: Independent processing units (nodes in a graph)
- **Edges**: Define data flow between executors with type safety
- **WorkflowContext**: Type-safe API for message passing (`WorkflowContext[T_In, T_Out]`)
- **Built-in OpenTelemetry**: Automatic tracing for all operations

**vs. AI Agents**: "While an AI agent and a workflow can involve multiple steps, they serve different purposes. An AI agent is driven by an LLM and dynamically determines steps based on context. A workflow is a predefined sequence that can include agents as components, designed for complex business processes with explicit control flow."

### 3. DevUI (Development Interface)

**What it is**: Browser-based testing interface for workflows and agents running locally (no Azure deployment needed).

**When to use**:
- **Rapid prototyping**: Build and test workflows iteratively
- **Debug complex flows**: Visual graph shows executor connections
- **Verify before deployment**: Catch errors locally (cheaper, faster)

**Key features**:
- **Visual workflow graph**: See all executors and edges
- **Real-time execution**: Watch workflow progress step-by-step
- **OpenTelemetry integration**: View traces for each operation

## Architecture

```mermaid
flowchart TB
    subgraph local["💻 Your Machine"]
        subgraph devui["DevUI (Port 8081)"]
            browser["Browser Interface<br/>Visual workflow testing"]
        end
        
        subgraph workflow["Agent Framework Workflow"]
            direction TB
            exec1["📁 discover_files<br/><i>Scan input/ for PDFs</i><br/>▼ List&lt;Path&gt;"]
            exec2["📋 create_analyzer<br/><i>Define extraction schema</i><br/>▼ Dict"]
            exec3["🔍 process_files<br/><i>Extract invoice fields</i><br/>▼ Dict"]
            exec4["💾 save_results<br/><i>Write JSON output</i><br/>▼ String"]
            
            exec1 -->|send_message| exec2
            exec2 -->|send_message| exec3
            exec3 -->|send_message| exec4
        end
        
        fs_in["📂 input/<br/>Invoice PDFs"]
        fs_out["📂 output/<br/>JSON results"]
    end
    
    subgraph azure["☁️ Azure"]
        cu["Azure AI Content Understanding<br/><i>Zero-shot field extraction</i><br/>REST API 2025-05-01-preview"]
    end
    
    browser -->|"Start workflow"| exec1
    exec1 -->|"Read files"| fs_in
    exec2 -->|"PUT /analyzers/{id}"| cu
    exec3 -->|"POST /:analyze<br/>GET /operations/{id}"| cu
    exec4 -->|"Write files"| fs_out
    exec4 -.->|"yield_output"| browser
    
    exec2 & exec3 -.->|"OTEL spans<br/>(if ENABLE_OTEL=true)"| otel["📊 OpenTelemetry<br/>Traces & Metrics"]
    
    style exec1 fill:#e3f2fd,stroke:#1976d2
    style exec2 fill:#e3f2fd,stroke:#1976d2
    style exec3 fill:#e3f2fd,stroke:#1976d2
    style exec4 fill:#c8e6c9,stroke:#388e3c
    style cu fill:#fff3e0,stroke:#f57c00
    style browser fill:#f3e5f5,stroke:#7b1fa2
    style otel fill:#fce4ec,stroke:#c2185b
```

### How the Workflow Executes

1. **DevUI** (browser) sends start signal → `discover_files`
2. **discover_files** scans `input/` directory → sends `List[Path]` via `ctx.send_message()`
3. **create_analyzer** calls Azure REST API to register extraction schema → sends `Dict{analyzer_id}`
4. **process_files** analyzes each PDF via Azure → sends `Dict{results}`
5. **save_results** writes JSON to `output/` → calls `ctx.yield_output()` (terminal node only)
6. **OpenTelemetry** (optional) captures HTTP spans for Azure API calls

### Key Patterns Demonstrated

**Data Flow Between Executors**:
```python
@executor(workflow_builder, "process_files")
async def process_files(ctx: WorkflowContext[Dict[str, Any], Never, Dict[str, Any]]):
    """Type-safe execution: Receive Dict, never yields, sends Dict"""
    analyzer_data = ctx.data  # Received from create_analyzer
    # ... processing logic ...
    await ctx.send_message("save_results", {"results": output})  # Send to save_results
```

**Terminal Nodes**:
```python
@executor(workflow_builder, "save_results")
async def save_results(ctx: WorkflowContext[Dict[str, Any], str, None]):
    """Terminal executor: Receive Dict, yields String, sends nothing"""
    data = ctx.data
    # ... save files ...
    ctx.yield_output(f"Saved {len(files)} files")  # ONLY terminal nodes yield
```

**Critical Rule**: Only the **terminal executor** (last node in the workflow) should call `ctx.yield_output()`. All intermediate executors use `ctx.send_message()` to pass data to downstream executors.

## 🚀 Art of the Possible: Extending with AI Agents

This sample shows a **deterministic workflow** (file scanning → REST API calls → file saving). But Agent Framework's real power emerges when you **mix deterministic operations with AI agents as workflow nodes**.

### Pattern 1: Agents Can Be Workflow Executors

The Agent Framework allows you to **add agents directly to workflows via edges**. When you add an agent to a workflow, it's automatically wrapped in an executor that handles the communication protocol.

```python
from agent_framework import WorkflowBuilder
from agent_framework.azure import AzureOpenAIChatClient
from azure.identity import AzureCliCredential

# Create the chat client
chat_client = AzureOpenAIChatClient(credential=AzureCliCredential())

# Create agents as executors
validation_agent = chat_client.create_agent(
    name="InvoiceValidator",
    instructions="""You are an invoice validation expert. Review the extracted invoice data and identify any issues:
    - Missing vendor name or invoice number
    - Unreasonable amounts (negative, absurdly high)
    - Invoice date outside reasonable range (last 2 years)
    Provide concise feedback on data quality."""
)

enrichment_agent = chat_client.create_agent(
    name="VendorEnricher",
    instructions="Given a vendor name, provide hypothetical CRM metadata: contact email, payment terms, credit status."
)

# Build workflow mixing deterministic executors + AI agents
workflow_builder = WorkflowBuilder()
workflow_builder.set_start_executor(discover_files)
workflow_builder.add_edge(discover_files, create_analyzer)
workflow_builder.add_edge(create_analyzer, process_files)
workflow_builder.add_edge(process_files, validation_agent)  # Agent as node
workflow_builder.add_edge(validation_agent, enrichment_agent)  # Agent to agent
workflow_builder.add_edge(enrichment_agent, save_results)
workflow = workflow_builder.build()
```

**Key insight**: Agents receive `ChatMessage` or `List[ChatMessage]`. To connect deterministic executors (outputting `Dict`) to agents, you need an **adapter executor** that converts data to `ChatMessage`.

### Pattern 2: Adapter Executors (Bridge Deterministic → Agent)

When connecting a deterministic executor (e.g., `process_files` outputting `Dict`) to an agent (expecting `ChatMessage`), use an adapter:

```python
from agent_framework import executor, WorkflowContext, ChatMessage, Role
from typing_extensions import Never

@executor(workflow_builder, "format_for_validation")
async def format_for_validation(ctx: WorkflowContext[Dict[str, Any], Never, ChatMessage]):
    """Convert invoice processing results to ChatMessage for AI validation"""
    results = ctx.data["results"]
    
    # Format as human-readable text for the agent
    summary = f"Processed {len(results)} invoices:\n"
    for filename, result in results.items():
        summary += f"\n**{filename}**\n"
        summary += f"- Vendor: {result.get('vendor_name', 'N/A')}\n"
        summary += f"- Invoice #: {result.get('invoice_number', 'N/A')}\n"
        summary += f"- Total: {result.get('total_amount', 'N/A')}\n"
        summary += f"- Date: {result.get('invoice_date', 'N/A')}\n"
    
    # Send as ChatMessage to the validation agent
    message = ChatMessage(role=Role.USER, text=summary)
    await ctx.send_message(message)
```

**Workflow with adapter**:
```
process_files → format_for_validation → validation_agent → save_results
  (Dict)            (Dict → ChatMessage)    (Agent)          (String)
```

### Pattern 3: Custom Agent Executors (Advanced Control)

For fine-grained control over agent behavior within workflows, create a custom executor that **wraps an agent**:

```python
from agent_framework import Executor, WorkflowContext, handler, ChatAgent, ChatMessage

class ValidationExecutor(Executor):
    """Custom executor wrapping an AI agent for invoice validation"""
    
    agent: ChatAgent
    
    def __init__(self, chat_client: AzureOpenAIChatClient, id: str = "validator"):
        # Create domain-specific agent
        self.agent = chat_client.create_agent(
            name=id,
            instructions="""Validate invoice data quality. Return JSON:
            {"valid": bool, "issues": [str], "confidence": float}"""
        )
        super().__init__(id=id)
    
    @handler
    async def validate(
        self, 
        data: Dict[str, Any], 
        ctx: WorkflowContext[str]
    ) -> None:
        """Accept invoice data, run agent validation, output summary"""
        results = data["results"]
        
        # Build validation prompt
        prompt_text = f"Validate {len(results)} invoices:\n{json.dumps(results, indent=2)}"
        messages = [ChatMessage(role="user", text=prompt_text)]
        
        # Run agent
        response = await self.agent.run(messages)
        
        # Extract validation result and send to next executor
        validation_summary = response.messages[-1].content
        await ctx.send_message(f"Validation: {validation_summary}")

# Use in workflow
validation_executor = ValidationExecutor(chat_client)
workflow_builder.add_edge(process_files, validation_executor)
workflow_builder.add_edge(validation_executor, save_results)
```

**Benefits of custom executors**:
- Control message types (not limited to `ChatMessage`)
- Manage agent threads and conversation history
- Add custom events for observability
- Integrate with workflow features (shared state, checkpoints)

### Pattern 4: Conditional Branching with Agents

Use agents for **intelligent routing decisions** based on content analysis:

```python
from agent_framework import Case, Default
from pydantic import BaseModel

class InvoiceClassification(BaseModel):
    """Structured output from classification agent"""
    category: str  # "high_value" | "normal" | "requires_review"
    confidence: float
    reason: str

# Classification agent with structured output
classifier_agent = chat_client.create_agent(
    name="InvoiceClassifier",
    instructions="Classify invoices: high_value (>$10k), normal, or requires_review (missing data).",
    response_format=InvoiceClassification  # Enforce JSON schema
)

# Conditional edges based on agent classification
workflow_builder.add_edge(process_files, format_for_classifier)
workflow_builder.add_edge(format_for_classifier, classifier_agent)

# Branch based on agent output
workflow_builder.add_conditional_edges(
    classifier_agent,
    lambda msg: msg.content["category"],  # Extract classification
    {
        Case("high_value"): "approval_workflow",
        Case("normal"): "save_results",
        Default(): "manual_review"
    }
)
```

**Architecture with AI-driven branching**:
```mermaid
flowchart TB
    A[process_files] --> B[format_for_classifier]
    B --> C[classifier_agent<br/>AI Classification]
    C -->|high_value| D[approval_workflow]
    C -->|normal| E[save_results]
    C -->|requires_review| F[manual_review]
    D --> G[human_approval]
    G --> E
```

### Why Mix Deterministic + AI?

| Pattern | When to Use | Example Use Case |
|---------|------------|------------------|
| **Pure Deterministic** (this sample) | Well-defined APIs, predictable data | Azure AI Content Understanding extraction |
| **Deterministic → Agent** | Validation, enrichment, classification | Invoice quality checks, vendor metadata lookup |
| **Agent → Deterministic** | Action execution after AI decision | Save files after approval, trigger API calls |
| **Agent → Agent** | Multi-step reasoning, revision loops | Draft writer → Reviewer → Final editor |
| **Conditional with Agents** | Smart routing, escalation paths | Route high-value invoices to approval queue |

### Real-World Extension Example

Here's how you'd extend **this sample** with validation and routing:

```python
# 1. Add adapter executor
@executor(workflow_builder, "prepare_for_validation")
async def prepare_for_validation(ctx: WorkflowContext[Dict[str, Any], Never, ChatMessage]):
    results = ctx.data["results"]
    summary = json.dumps(results, indent=2)
    await ctx.send_message(ChatMessage(role=Role.USER, text=f"Validate:\n{summary}"))

# 2. Add validation agent
validation_agent = chat_client.create_agent(
    name="InvoiceValidator",
    instructions="Check for missing fields, unreasonable amounts, or data quality issues."
)

# 3. Add conditional routing agent
routing_agent = chat_client.create_agent(
    name="InvoiceRouter",
    instructions="Classify as 'auto_save' or 'needs_review'.",
    response_format=InvoiceClassification
)

# 4. Rebuild workflow
workflow_builder.add_edge(process_files, prepare_for_validation)
workflow_builder.add_edge(prepare_for_validation, validation_agent)
workflow_builder.add_edge(validation_agent, routing_agent)
workflow_builder.add_conditional_edges(
    routing_agent,
    lambda msg: msg.content["category"],
    {
        Case("auto_save"): save_results,
        Default(): manual_review_executor
    }
)
```

**The Agent Framework advantage**: Start with deterministic operations (fast, predictable), add AI agents where they provide unique value (validation, classification, enrichment), and test the entire pipeline locally in DevUI before deployment.

## Key Concept

This workflow demonstrates **document processing orchestration** with clear separation of concerns:

1. **discover_files** → Scans input directory for PDFs
2. **create_analyzer** → Creates Azure AI analyzer with invoice schema
3. **process_files** → Analyzes each file and collects results
4. **save_results** → Saves JSON output and yields summary

Each executor is independently testable and shows data flow explicitly via `ctx.send_message()`.

## Prerequisites

- **Azure CLI**: Authenticated (`az login`)
- **Python**: Version 3.9-3.11
- **Azure AI Services**: Cognitive Services or AI Foundry endpoint with Content Understanding enabled
- **Dependencies**: Listed in `requirements.txt`

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    DevUI (Port 8081)                         │
│         Interactive Workflow Testing Interface               │
└────────────────────┬─────────────────────────────────────────┘
                     │ HTTP + WebSocket
                     ▼
┌──────────────────────────────────────────────────────────────┐
│             Multi-Step Workflow (4 Executors)                │
│                                                              │
│  ┌────────────┐      ┌────────────┐      ┌────────────┐      │
│  │ discover_  │──────▶│  create_   │──────▶│ process_│      │
│  │   files    │ List │  analyzer  │ Dict │   files    │      │
│  │            │◀Path▶│            │◀─────▶│         │      │
│  └────────────┘      └────────────┘      └──────┬─────┘      │
│                                                 │ Dict       │
│                                                 ▼            │
│                                          ┌────────────┐      │
│                                          │   save_    │      │
│                                          │  results   │      │
│                                          └────────────┘      │
│                                                              │
│  Each node yields individual output for DevUI visibility     │
└────────────────────┬─────────────────────────────────────────┘
                     │ HTTPS + Bearer Token + OTEL Spans
                     ▼
┌──────────────────────────────────────────────────────────────┐
│       Azure AI Content Understanding REST API                │
│  - PUT  /contentunderstanding/analyzers/{id}                 │
│  - POST /contentunderstanding/analyzers/{id}:analyze         │
│  - GET  /contentunderstanding/operations/{operationId}       │
│  - DELETE /contentunderstanding/analyzers/{id}               │
└──────────────────────────────────────────────────────────────┘
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Authenticate with Azure CLI

```bash
az login
az account show  # Verify authentication
```

### 3. Configure Environment

```bash
# Copy the template
cp .env.template .env

# Edit .env and set:
# AZURE_AI_SERVICE_ENDPOINT=https://<your-resource>.cognitiveservices.azure.com
# AZURE_AI_SERVICE_API_VERSION=2025-05-01-preview
# ENABLE_OTEL=true  # Optional: Enable OpenTelemetry tracing
```

**Important**: The endpoint should be the base URL **without** `/api/projects/...` path. The client handles path normalization automatically.

### 4. Add Invoice Files

```bash
# Place PDF, JPG, or PNG invoice files in the input/ directory
cp ~/Documents/invoices/*.pdf ./input/
```

### 5. Run the Workflow

```bash
python main.py
```

The DevUI will open automatically at `http://localhost:8081`.

## Using the Workflow in DevUI

1. **Browser opens** at `http://localhost:8081`
2. **Select "Invoice Processing"** workflow
3. **Enter command**: `Process invoices` (or any text - it's ignored)
4. **Click "Run"** to execute all 4 steps
5. **View outputs**: Each executor node shows its own output in the DevUI graph

### Workflow Execution Steps

- **Step 1 (discover_files)**: Shows file count and names found
- **Step 2 (create_analyzer)**: Shows analyzer ID and field count
- **Step 3 (process_files)**: Shows success/failure counts per file
- **Step 4 (save_results)**: Shows final summary and output directory

## Expected Console Output

```text
🎯 Launching Invoice Processing Workflow in DevUI...
============================================================
DevUI URL: http://localhost:8081
Workflow: Invoice Processing

============================================================
Step 1: Discover Files (Auto-start)
============================================================
Trigger received: 'Process invoices' (ignored)
Input Directory: c:\...\input
📄 Found 2 invoice file(s):
   - Contoso_Invoice_10045.pdf
   - Tailspin_Invoice_A-9027.pdf
✅ File discovery complete, sending to next step

============================================================
Step 2: Create Analyzer
============================================================
Received 2 file path(s) from previous step
🔐 Initializing Content Understanding client...
✅ Client initialized
📋 Creating analyzer 'invoice-analyzer-20250122103045'...
   Schema: 25 fields defined
✅ Analyzer created successfully
✅ Analyzer info sent to next step

============================================================
Step 3: Process Files
============================================================
Analyzer ID: invoice-analyzer-20250122103045
Processing 2 file(s)...

🔍 Processing: Contoso_Invoice_10045.pdf
⏳ Analyzing content...
✅ Analysis complete: Succeeded

🔍 Processing: Tailspin_Invoice_A-9027.pdf
⏳ Analyzing content...
✅ Analysis complete: Succeeded

🧹 Cleaning up analyzer...
✅ Analyzer deleted
✅ Processed 2 file(s), sending to next step

============================================================
Step 4: Save Results
============================================================
Output Directory: c:\...\output
Saving 2 result(s)...

💾 Saving: Contoso_Invoice_10045.pdf
   Saved to: Contoso_Invoice_10045_result.json
   Extracted 15 field(s):
      InvoiceNumber: 10045 (confidence: 0.98)
      IssueDate: 2024-01-15 (confidence: 0.95)
      SellerName: Contoso Ltd. (confidence: 0.99)
      BuyerName: Microsoft Corporation (confidence: 0.97)
      Total: 5249.97 (confidence: 0.96)

============================================================
📊 Processing Complete
============================================================
✅ Successfully processed: 2 file(s)
❌ Failed: 0 file(s)
📁 Results saved to: c:\...\output
```

## OpenTelemetry Tracing

When `ENABLE_OTEL=true` is set, the workflow emits distributed traces for all HTTP operations:

- **Spans**: `content_understanding.create_analyzer`, `content_understanding.analyze_content`, `content_understanding.delete_analyzer`
- **Attributes**: HTTP status codes, analyzer IDs, file paths, field counts
- **Status**: OK for successful operations, ERROR for failures

View traces in Application Insights or any OTLP-compatible backend.

## Output Files

After execution, the `output/` directory contains JSON files for each processed invoice:

```text
output/
├── Contoso_Invoice_10045_result.json
├── Tailspin_Invoice_A-9027_result.json
└── ...
```

Each JSON file includes:
- **status**: "Succeeded" or "Failed"
- **result.contents[0].fields**: Extracted field values with confidence scores
- **result.contents[0].markdown**: Document text representation
- **result.contents[0].pages**: Page-level metadata (dimensions, word positions)

## Invoice Schema (31 Fields)

The analyzer extracts comprehensive invoice data:

**Header**: InvoiceNumber, IssueDate, DueDate, Terms, Currency, PONumber

**Seller**: SellerName, SellerAddressLine1, SellerCity, SellerState, SellerPostalCode, SellerCountry, SellerEmail, SellerPhone, SellerTaxId

**Buyer**: BuyerName, BuyerAddressLine1, BuyerCity, BuyerState, BuyerPostalCode, BuyerEmail

**Line Items**: LineItemsDescription

**Totals**: Subtotal, DiscountAmount, ShippingAmount, TaxTotal, Total, PaidToDate, BalanceDue

**Payment**: RemitToName, PaymentInstructions

## Key Implementation Details

### No Official Python SDK

**Important**: Azure AI Content Understanding **does not have an official Python SDK**. This sample uses direct REST API calls via the `requests` library, following our constitutional principle of "linear code over abstraction" (Principle VIII).

### Authentication: Auto-Scope Detection

The `ContentUnderstandingClient` automatically detects endpoint type and uses the correct OAuth scope:
- **AI Foundry**: `https://ai.azure.com/.default`
- **Cognitive Services**: `https://cognitiveservices.azure.com/.default`

### Response Structure Preservation

The client returns the **full API response** including the `status` field, not just the inner `result` object. This ensures accurate success/failure detection in the workflow.

### Environment Variable Validation

All environment variables are validated with **NO fallback values** to prevent accidental exposure of sensitive configuration in public repositories.

## Extending This Workflow

### 1. Add Conditional Routing

```python
from agent_framework import WorkflowBuilder

workflow = (
    WorkflowBuilder()
    .add_conditional_edge(
        process_files,
        condition=lambda result: result['total_amount'] > 10000,
        true_target=high_value_review,
        false_target=auto_approve
    )
    .build()
)
```

### 2. Add Agent-Based Review

```python
from agent_framework import ChatClientAgent

review_agent = ChatClientAgent(
    name="InvoiceReviewer",
    instructions="Review extracted invoice fields for accuracy",
    chat_client=OpenAIChatClient()
)

workflow = WorkflowBuilder().add_edge(process_files, review_agent).build()
```

### 3. Add Error Handling

```python
@executor(id="validate_fields")
async def validate_fields(results, ctx):
    for result in results:
        fields = result.get("result", {}).get("contents", [{}])[0].get("fields", {})
        if "Total" in fields and fields["Total"].get("confidence", 0) < 0.85:
            await ctx.yield_output(f"⚠️ Low confidence on Total: {fields['Total']}")
```

## Project Structure

```text
azure_ai_content_understanding/
├── main.py                      # Workflow definition (4 executors)
├── content_understanding_client.py  # REST API client with OTEL
├── requirements.txt             # Python dependencies
├── .env.template                # Configuration template
├── .env                         # Your configuration (gitignored)
├── README.md                    # This file
├── input/                       # Invoice files (PDF, JPG, PNG)
└── output/                      # JSON results
```

## Troubleshooting

### Error: "AZURE_AI_SERVICE_ENDPOINT environment variable not set"

**Solution**: Copy `.env.template` to `.env` and configure your endpoint.

### Error: "Authentication failed" (401)

**Solution**: Run `az login` and ensure your Azure CLI session is active.

### Error: "baseAnalyzerId required" (400)

**Solution**: The 2025-05-01-preview API version requires `baseAnalyzerId`. This sample uses `"prebuilt-documentAnalyzer"` as the base.

### False "Failed" Status with Valid JSON Output

**Solution**: This was fixed in the current version. The client now returns the full API response with the `status` field preserved.

## Useful Links

### Azure AI Content Understanding
- [REST API Reference](https://learn.microsoft.com/rest/api/aiservices/content-understanding/overview) - Complete API documentation
- [Content Understanding Overview](https://learn.microsoft.com/azure/ai-services/content-understanding/overview) - Service concepts and capabilities

### Microsoft Agent Framework
- [Agent Framework Documentation](https://learn.microsoft.com/agent-framework/) - Official framework docs
- [Workflow Builder Guide](https://learn.microsoft.com/agent-framework/workflows) - Multi-step workflow patterns
- [WorkflowContext API](https://learn.microsoft.com/agent-framework/api/workflowcontext) - Data passing between executors
- [DevUI Documentation](https://learn.microsoft.com/agent-framework/devui) - Local testing interface

### OpenTelemetry
- [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/) - Observability instrumentation
- [Azure Monitor Integration](https://learn.microsoft.com/azure/azure-monitor/app/opentelemetry-enable) - Send traces to Application Insights

## Related Samples

- [Getting Started with Workflows](../../../docs/workflows-getting-started.md) - Basic workflow patterns
- [Agent Tools](../agent_tools/) - Function calling in agents
- [Multi-Agent Workflows](../multi_agent/) - Complex agent orchestration

## License

This sample follows the Microsoft Agent Framework project license.
