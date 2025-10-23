"""
Concept: Azure AI Content Understanding Multi-Step Workflow
Learning Objective: Build an Agent Framework workflow with multiple executors
that pass typed data between nodes.

What This Demonstrates:
- Four-executor workflow with @executor decorators
- Type-safe data passing via WorkflowContext[T_Out] and ctx.send_message()
- File I/O: Read from input/, save to output/
- Pure deterministic steps (no LLM calls)
- Visual workflow graph in DevUI
- REST API layer separated into content_understanding_client.py

Workflow Graph:
discover_files → create_analyzer → process_files → save_results
  List[Path]      Dict[str, Any]    Dict[str, Any]    str (yielded)

Key Pattern: Terminal nodes use WorkflowContext[Never, T_W_Out] to yield final output.
"""
import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from typing_extensions import Never

from dotenv import load_dotenv
from agent_framework import WorkflowBuilder, WorkflowContext, executor
from agent_framework.devui import serve

from content_understanding_client import ContentUnderstandingClient

# Load environment variables from .env file
load_dotenv()

# Validate environment variables (NO fallbacks)
endpoint = os.getenv("AZURE_AI_SERVICE_ENDPOINT")
if not endpoint:
    raise ValueError(
        "❌ AZURE_AI_SERVICE_ENDPOINT environment variable not set.\n"
        "💡 Solution: Copy .env.template to .env and configure your endpoint.\n"
        "   Format: https://<your-resource>.cognitiveservices.azure.com"
    )

api_version = os.getenv("AZURE_AI_SERVICE_API_VERSION", "2024-12-01-preview")

# Define directory paths
SCRIPT_DIR = Path(__file__).parent
INPUT_DIR = SCRIPT_DIR / "input"
OUTPUT_DIR = SCRIPT_DIR / "output"

# Create directories if they don't exist
INPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# Invoice analyzer schema definition (shared across executors)
def get_invoice_schema() -> dict:
    """
    Returns comprehensive invoice extraction schema.
    
    Uses baseAnalyzerId="prebuilt-documentAnalyzer" (required in 2025-05-01-preview).
    This base analyzer provides flexibility for custom field schemas beyond invoices.
    """
    return {
        "description": "Custom invoice analyzer - extracts comprehensive invoice fields",
        "baseAnalyzerId": "prebuilt-documentAnalyzer",  # Required in 2025-05-01-preview
        "config": {
            "returnDetails": True,
            "estimateFieldSourceAndConfidence": True
        },
        "fieldSchema": {
            "fields": {
                # Invoice header fields
                "InvoiceNumber": {
                    "type": "string",
                    "method": "extract",
                    "description": "Invoice number or identifier"
                },
                "IssueDate": {
                    "type": "string",
                    "method": "extract",
                    "description": "Date the invoice was issued (YYYY-MM-DD format)"
                },
                "DueDate": {
                    "type": "string",
                    "method": "extract",
                    "description": "Payment due date (YYYY-MM-DD format)"
                },
                "Terms": {
                    "type": "string",
                    "method": "extract",
                    "description": "Payment terms (e.g., 'Net 30', 'Due on Receipt')"
                },
                "Currency": {
                    "type": "string",
                    "method": "extract",
                    "description": "Currency code (e.g., 'USD', 'EUR')"
                },
                "PONumber": {
                    "type": "string",
                    "method": "extract",
                    "description": "Purchase order number"
                },
                
                # Seller information
                "SellerName": {
                    "type": "string",
                    "method": "extract",
                    "description": "Name of the seller/vendor company"
                },
                "SellerAddressLine1": {
                    "type": "string",
                    "method": "extract",
                    "description": "Seller street address"
                },
                "SellerCity": {
                    "type": "string",
                    "method": "extract",
                    "description": "Seller city"
                },
                "SellerState": {
                    "type": "string",
                    "method": "extract",
                    "description": "Seller state or province"
                },
                "SellerPostalCode": {
                    "type": "string",
                    "method": "extract",
                    "description": "Seller postal/zip code"
                },
                "SellerCountry": {
                    "type": "string",
                    "method": "extract",
                    "description": "Seller country"
                },
                "SellerEmail": {
                    "type": "string",
                    "method": "extract",
                    "description": "Seller email address"
                },
                "SellerPhone": {
                    "type": "string",
                    "method": "extract",
                    "description": "Seller phone number"
                },
                "SellerTaxId": {
                    "type": "string",
                    "method": "extract",
                    "description": "Seller tax ID or EIN"
                },
                
                # Buyer information
                "BuyerName": {
                    "type": "string",
                    "method": "extract",
                    "description": "Name of the buyer/customer"
                },
                "BuyerAddressLine1": {
                    "type": "string",
                    "method": "extract",
                    "description": "Buyer street address"
                },
                "BuyerCity": {
                    "type": "string",
                    "method": "extract",
                    "description": "Buyer city"
                },
                "BuyerState": {
                    "type": "string",
                    "method": "extract",
                    "description": "Buyer state or province"
                },
                "BuyerPostalCode": {
                    "type": "string",
                    "method": "extract",
                    "description": "Buyer postal/zip code"
                },
                "BuyerEmail": {
                    "type": "string",
                    "method": "extract",
                    "description": "Buyer email address"
                },
                
                # Line items
                "LineItemsDescription": {
                    "type": "string",
                    "method": "extract",
                    "description": "Description of all line items on the invoice"
                },
                
                # Summary/totals
                "Subtotal": {
                    "type": "number",
                    "method": "extract",
                    "description": "Subtotal amount before tax and other charges"
                },
                "DiscountAmount": {
                    "type": "number",
                    "method": "extract",
                    "description": "Total discount amount"
                },
                "ShippingAmount": {
                    "type": "number",
                    "method": "extract",
                    "description": "Shipping or delivery charges"
                },
                "TaxTotal": {
                    "type": "number",
                    "method": "extract",
                    "description": "Total tax amount"
                },
                "Total": {
                    "type": "number",
                    "method": "extract",
                    "description": "Total invoice amount (final amount due)"
                },
                "PaidToDate": {
                    "type": "number",
                    "method": "extract",
                    "description": "Amount already paid"
                },
                "BalanceDue": {
                    "type": "number",
                    "method": "extract",
                    "description": "Outstanding balance due"
                },
                
                # Payment information
                "RemitToName": {
                    "type": "string",
                    "method": "extract",
                    "description": "Name to remit payment to"
                },
                "PaymentInstructions": {
                    "type": "string",
                    "method": "extract",
                    "description": "Payment instructions or notes"
                }
            }
        }
    }


# Step 1: Discover invoice files in input directory
@executor(id="discover_files")
async def discover_files(trigger: str, ctx: WorkflowContext[List[Path]]) -> None:
    """
    Step 1: Scan input directory for invoice files.
    
    Scans INPUT_DIR for PDF/JPG/PNG files and sends List[Path] downstream.
    The trigger parameter is required by the workflow signature but unused here.
    
    Args:
        trigger: DevUI trigger string (ignored - workflow auto-scans directory)
        ctx: Sends List[Path] to next executor
    """
    print("\n" + "="*60)
    print("Step 1: Discover Files (Auto-start)")
    print("="*60)
    print(f"Trigger received: '{trigger}' (ignored)")
    print(f"Input Directory: {INPUT_DIR}")
    
    # Find all invoice files
    invoice_files = list(INPUT_DIR.glob("*.pdf")) + list(INPUT_DIR.glob("*.jpg")) + list(INPUT_DIR.glob("*.png"))
    
    if not invoice_files:
        print(f"⚠️ No invoice files found in {INPUT_DIR}")
        print("💡 Place PDF, JPG, or PNG invoice files in the input/ directory")
        # Send empty list to continue workflow (downstream executors can handle gracefully)
        await ctx.send_message([])
        return
    
    print(f"📄 Found {len(invoice_files)} invoice file(s):")
    for file_path in invoice_files:
        print(f"   - {file_path.name}")
    
    # Send the list of files to the next executor
    await ctx.send_message(invoice_files)
    print("✅ File discovery complete, sending to next step")


# Step 2: Create analyzer with comprehensive schema
@executor(id="create_analyzer")
async def create_analyzer(file_paths: List[Path], ctx: WorkflowContext[Dict[str, Any]]) -> None:
    """
    Step 2: Create Content Understanding analyzer with invoice schema.
    
    Receives file paths, creates analyzer via REST API, sends analyzer config downstream.
    
    Args:
        file_paths: Invoice file paths from discover_files
        ctx: Sends Dict[analyzer_id, file_paths, client_config] to next executor
    """
    print("\n" + "="*60)
    print("Step 2: Create Analyzer")
    print("="*60)
    print(f"Received {len(file_paths)} file path(s) from previous step")
    
    if not file_paths:
        print("⚠️ No files to process, skipping analyzer creation")
        await ctx.send_message({"analyzer_id": None, "file_paths": []})
        return
    
    # Initialize Content Understanding client
    print("🔐 Initializing Content Understanding client...")
    client = ContentUnderstandingClient(endpoint, api_version)
    print("✅ Client initialized")
    
    # Create analyzer with unique ID
    analyzer_id = f"invoice-analyzer-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    analyzer_definition = get_invoice_schema()
    
    print(f"📋 Creating analyzer '{analyzer_id}'...")
    print(f"   Schema: {len(analyzer_definition['fieldSchema']['fields'])} fields defined")
    
    analyzer_result = client.create_analyzer(analyzer_id, analyzer_definition)
    
    if not analyzer_result:
        print("❌ Failed to create analyzer")
        await ctx.send_message({"analyzer_id": None, "file_paths": []})
        return
    
    print("✅ Analyzer created successfully")
    
    # Send analyzer_id and file_paths to next executor
    await ctx.send_message({
        "analyzer_id": analyzer_id,
        "file_paths": file_paths,
        "client_config": {
            "endpoint": endpoint,
            "api_version": api_version
        }
    })
    print("✅ Analyzer info sent to next step")


# Step 3: Process each file through Content Understanding API
@executor(id="process_files")
async def process_files(analyzer_data: Dict[str, Any], ctx: WorkflowContext[Dict[str, Any]]) -> None:
    """
    Step 3: Process invoice files through Content Understanding API.
    
    Receives analyzer config, processes each file, cleans up analyzer, sends results downstream.
    
    Args:
        analyzer_data: Dict[analyzer_id, file_paths, client_config] from create_analyzer
        ctx: Sends Dict[results, analyzer_id] to next executor
    """
    print("\n" + "="*60)
    print("Step 3: Process Files")
    print("="*60)
    
    analyzer_id = analyzer_data.get("analyzer_id")
    file_paths = analyzer_data.get("file_paths", [])
    client_config = analyzer_data.get("client_config", {})
    
    if not analyzer_id or not file_paths:
        print("⚠️ No analyzer or files to process")
        await ctx.send_message({"results": [], "analyzer_id": None})
        return
    
    print(f"Analyzer ID: {analyzer_id}")
    print(f"Processing {len(file_paths)} file(s)...")
    
    # Reinitialize client (could also be passed through, but this demonstrates clean separation)
    client = ContentUnderstandingClient(
        client_config.get("endpoint", endpoint),
        client_config.get("api_version", api_version)
    )
    
    results = []
    
    for file_path in file_paths:
        print(f"\n🔍 Processing: {file_path.name}")
        
        try:
            print("⏳ Analyzing content...")
            result = client.analyze_content(analyzer_id, str(file_path))
            
            # Store result with file info
            results.append({
                "file_name": file_path.name,
                "file_stem": file_path.stem,
                "result": result,
                "status": result.get("status", "Unknown")
            })
            
            print(f"✅ Analysis complete: {result.get('status')}")
            
        except Exception as e:
            print(f"❌ Error processing {file_path.name}: {e}")
            results.append({
                "file_name": file_path.name,
                "file_stem": file_path.stem,
                "result": None,
                "status": "Failed",
                "error": str(e)
            })
    
    # Cleanup: Delete the analyzer
    print(f"\n🧹 Cleaning up analyzer...")
    try:
        client.delete_analyzer(analyzer_id)
        print("✅ Analyzer deleted")
    except Exception as e:
        print(f"⚠️ Failed to delete analyzer: {e}")
    
    # Send results to next executor
    await ctx.send_message({
        "results": results,
        "analyzer_id": analyzer_id
    })
    print(f"✅ Processed {len(results)} file(s), sending to next step")


# Step 4: Save results to output directory and yield final summary
@executor(id="save_results")
async def save_results(processing_data: Dict[str, Any], ctx: WorkflowContext[Never, str]) -> None:
    """
    Step 4 (Terminal): Save JSON results and yield workflow summary.
    
    Receives processing results, saves JSON files to output/, yields final summary string.
    Terminal nodes use WorkflowContext[Never, T_W_Out] to signal no downstream messages.
    
    Args:
        processing_data: Dict[results, analyzer_id] from process_files
        ctx: Yields str summary (no send_message calls)
    """
    print("\n" + "="*60)
    print("Step 4: Save Results")
    print("="*60)
    
    results = processing_data.get("results", [])
    analyzer_id = processing_data.get("analyzer_id")
    
    if not results:
        summary = "⚠️ No results to save"
        print(summary)
        await ctx.yield_output(summary)
        return
    
    print(f"Output Directory: {OUTPUT_DIR}")
    print(f"Saving {len(results)} result(s)...")
    
    processed_count = 0
    failed_count = 0
    
    for item in results:
        file_name = item["file_name"]
        file_stem = item["file_stem"]
        result = item["result"]
        status = item["status"]
        
        print(f"\n💾 Saving: {file_name}")
        
        # Save raw JSON response
        output_filename = f"{file_stem}_result.json"
        output_path = OUTPUT_DIR / output_filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result or {"error": item.get("error")}, f, indent=2, ensure_ascii=False)
        
        print(f"   Saved to: {output_path.name}")
        
        # Display key extracted fields if successful
        if status == "Succeeded" and result:
            result_data = result.get("result", {})
            contents = result_data.get("contents", [])
            
            if contents:
                fields = contents[0].get("fields", {})
                print(f"   Extracted {len(fields)} field(s):")
                
                # Show key fields
                key_fields = ["InvoiceNumber", "IssueDate", "SellerName", "BuyerName", "Total"]
                for field_name in key_fields:
                    if field_name in fields:
                        field_data = fields[field_name]
                        value = field_data.get("valueString") or field_data.get("valueNumber")
                        confidence = field_data.get("confidence", 0)
                        print(f"      {field_name}: {value} (confidence: {confidence:.2f})")
                
                processed_count += 1
        else:
            failed_count += 1
            print(f"   Status: {status}")
    
    # Create final summary message
    summary = (
        f"\n{'='*60}\n"
        f"📊 Processing Complete\n"
        f"{'='*60}\n"
        f"✅ Successfully processed: {processed_count} file(s)\n"
        f"❌ Failed: {failed_count} file(s)\n"
        f"📁 Results saved to: {OUTPUT_DIR}\n"
        f"🔍 Analyzer: {analyzer_id}\n"
        f"\n💡 Next Steps:\n"
        f"   1. Review JSON files in {OUTPUT_DIR}\n"
        f"   2. Examine extracted fields and confidence scores\n"
        f"   3. Validate extraction accuracy against source invoices\n"
        f"{'='*60}"
    )
    
    print(summary)
    
    # Yield the final workflow output
    await ctx.yield_output(summary)


# Build the multi-step workflow (4 nodes with edges showing data flow)
workflow = (
    WorkflowBuilder(
        name="Invoice Processing",
        description="Multi-step workflow that processes invoice files from input/ directory and saves results to output/ directory"
    )
    .add_edge(discover_files, create_analyzer)
    .add_edge(create_analyzer, process_files)
    .add_edge(process_files, save_results)
    .set_start_executor(discover_files)
    .build()
)


def main():
    """Launch the Content Understanding workflow in DevUI"""
    print("🎯 Launching Invoice Processing Workflow in DevUI...")
    print("=" * 60)
    print("DevUI URL: http://localhost:8081")
    print("Workflow: Invoice Processing")
    print("\n📌 How to test:")
    print('   1. Place invoice files (PDF, JPG, PNG) in input/ directory')
    print('   2. Browser opens automatically at http://localhost:8081')
    print('   3. Select "Invoice Processing" workflow')
    print('   4. Enter command: "Process invoices"')
    print('   5. Click "Run" to execute the workflow')
    print('   6. View results in output/ directory (raw JSON files)')
    print("=" * 60)
    
    # Launch DevUI with the workflow (using port 8081 to avoid conflicts)
    serve(entities=[workflow], port=8081, auto_open=True)


if __name__ == "__main__":
    main()
