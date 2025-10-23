"""
Azure AI Content Understanding REST API Client

Clean wrapper for Content Understanding REST API (no official Python SDK available).
Handles authentication, analyzer CRUD, content analysis, and long-running operation polling.

OpenTelemetry Support:
Set ENABLE_OTEL=true to trace all HTTP operations with span names, durations, and status codes.
"""
import os
import time
import requests
from typing import Dict, Any, Optional
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

# OpenTelemetry imports (graceful degradation if not available)
try:
    from opentelemetry import trace
    from opentelemetry.trace import Status, StatusCode
    OTEL_ENABLED = os.getenv("ENABLE_OTEL", "false").lower() == "true"
    if OTEL_ENABLED:
        tracer = trace.get_tracer(__name__)
        print("✅ OpenTelemetry enabled for ContentUnderstandingClient")
    else:
        tracer = None
except ImportError:
    OTEL_ENABLED = False
    tracer = None


class ContentUnderstandingClient:
    """
    REST API client for Azure AI Content Understanding.
    
    Handles analyzer lifecycle, content analysis, and operation polling with authentication.
    """
    
    def __init__(self, endpoint: str, api_version: str = "2025-05-01-preview"):
        """
        Initialize Content Understanding client.
        
        Args:
            endpoint: Azure AI endpoint (Cognitive Services or AI Foundry base URL).
                     AI Foundry: Use base service URL, NOT project path.
                     Example: https://<resource>.services.ai.azure.com
                     NOT: https://<resource>.services.ai.azure.com/api/projects/<project>
            api_version: API version (default: 2025-05-01-preview)
        """
        # Strip AI Foundry project path if present
        # https://xxx.services.ai.azure.com/api/projects/yyy → https://xxx.services.ai.azure.com
        if "/api/projects/" in endpoint:
            # Extract the base service endpoint
            endpoint = endpoint.split("/api/projects/")[0]
        
        self.endpoint = endpoint.rstrip('/')
        self.api_version = api_version
        self._token_provider = None
        
    def _get_auth_token(self) -> str:
        """
        Get Azure authentication token.
        
        Scope selection:
        - AI Foundry endpoints (*.ai.azure.com): https://ai.azure.com/.default
        - Cognitive Services endpoints: https://cognitiveservices.azure.com/.default
        """
        if self._token_provider is None:
            credential = DefaultAzureCredential()
            
            # Determine scope based on endpoint type
            if "ai.azure.com" in self.endpoint:
                scope = "https://ai.azure.com/.default"  # AI Foundry
            else:
                scope = "https://cognitiveservices.azure.com/.default"  # Cognitive Services
            
            self._token_provider = get_bearer_token_provider(
                credential, 
                scope
            )
        return self._token_provider()
    
    def _get_headers(self, include_content_type: bool = True) -> Dict[str, str]:
        """Build HTTP headers with authentication and optional Content-Type"""
        token = self._get_auth_token()
        headers = {"Authorization": f"Bearer {token}"}
        if include_content_type:
            headers["Content-Type"] = "application/json"
        return headers
    
    def create_analyzer(
        self, 
        analyzer_id: str, 
        analyzer_definition: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Create Content Understanding analyzer via PUT request.
        
        Args:
            analyzer_id: Unique analyzer identifier
            analyzer_definition: Schema defining extraction fields and rules
            
        Returns:
            Analyzer creation response or None if failed
        """
        span_name = "content_understanding.create_analyzer"
        
        if OTEL_ENABLED and tracer:
            with tracer.start_as_current_span(span_name) as span:
                span.set_attribute("analyzer_id", analyzer_id)
                span.set_attribute("field_count", len(analyzer_definition.get("fieldSchema", {}).get("fields", {})))
                return self._create_analyzer_impl(analyzer_id, analyzer_definition, span)
        else:
            return self._create_analyzer_impl(analyzer_id, analyzer_definition, None)
    
    def _create_analyzer_impl(
        self, 
        analyzer_id: str, 
        analyzer_definition: Dict[str, Any],
        span=None
    ) -> Optional[Dict[str, Any]]:
        """Internal implementation of create_analyzer."""
        url = f"{self.endpoint}/contentunderstanding/analyzers/{analyzer_id}"
        params = {"api-version": self.api_version}
        headers = self._get_headers()
        
        print(f"📋 Creating analyzer: {analyzer_id}")
        response = requests.put(url, params=params, headers=headers, json=analyzer_definition)
        
        if span:
            span.set_attribute("http.status_code", response.status_code)
        
        if response.status_code in [200, 201]:
            print(f"✅ Analyzer created successfully")
            if span:
                span.set_status(Status(StatusCode.OK))
            return response.json()
        else:
            print(f"❌ Failed to create analyzer: {response.status_code}")
            print(f"   Response: {response.text}")
            if span:
                span.set_status(Status(StatusCode.ERROR, f"HTTP {response.status_code}"))
            return None
    
    def analyze_content(
        self, 
        analyzer_id: str, 
        file_path: str
    ) -> Optional[Dict[str, Any]]:
        """
        Analyze content using specified analyzer (long-running operation).
        
        Args:
            analyzer_id: Analyzer to use for extraction
            file_path: Path to file to analyze
            
        Returns:
            Complete operation response (status + result) or None if failed
        """
        span_name = "content_understanding.analyze_content"
        
        if OTEL_ENABLED and tracer:
            with tracer.start_as_current_span(span_name) as span:
                span.set_attribute("analyzer_id", analyzer_id)
                span.set_attribute("file_path", file_path)
                return self._analyze_content_impl(analyzer_id, file_path, span)
        else:
            return self._analyze_content_impl(analyzer_id, file_path, None)
    
    def _analyze_content_impl(
        self, 
        analyzer_id: str, 
        file_path: str,
        span=None
    ) -> Optional[Dict[str, Any]]:
        """Internal implementation of analyze_content."""
        url = f"{self.endpoint}/contentunderstanding/analyzers/{analyzer_id}:analyze"
        params = {"api-version": self.api_version}
        headers = self._get_headers(include_content_type=False)
        
        print(f"🔍 Analyzing file: {file_path}")
        
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = requests.post(url, params=params, headers=headers, files=files)
        
        if span:
            span.set_attribute("http.status_code", response.status_code)
        
        if response.status_code == 202:
            # Long-running operation - get operation location
            operation_url = response.headers.get("Operation-Location")
            print(f"✅ Analysis started")
            print(f"   Operation URL: {operation_url}")
            return self._poll_operation(operation_url, span)
        else:
            print(f"❌ Failed to start analysis: {response.status_code}")
            print(f"   Response: {response.text}")
            if span:
                span.set_status(Status(StatusCode.ERROR, f"HTTP {response.status_code}"))
            return None
    
    def _poll_operation(self, operation_url: str, span=None) -> Optional[Dict[str, Any]]:
        """
        Poll long-running operation until completion (2-second intervals).
        
        Args:
            operation_url: Operation-Location URL from 202 response
            span: Optional OpenTelemetry span
            
        Returns:
            Complete operation response (includes status + result) or None if polling failed
        """
        headers = {"Authorization": f"Bearer {self._get_auth_token()}"}
        
        while True:
            response = requests.get(operation_url, headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                status = result.get("status")
                
                if status == "Succeeded":
                    print("✅ Analysis completed successfully")
                    if span:
                        span.set_status(Status(StatusCode.OK))
                    return result  # Full response including status
                elif status in ["Failed", "Canceled"]:
                    print(f"❌ Analysis {status.lower()}")
                    error = result.get("error", {})
                    if error:
                        print(f"   Error: {error.get('message', 'Unknown error')}")
                    if span:
                        span.set_status(Status(StatusCode.ERROR, f"Analysis {status}"))
                    return result  # Return response with failure details
                else:
                    print(f"⏳ Status: {status}... waiting")
                    time.sleep(2)
            else:
                print(f"❌ Failed to poll operation: {response.status_code}")
                if span:
                    span.set_status(Status(StatusCode.ERROR, f"HTTP {response.status_code}"))
                return None
    
    def delete_analyzer(self, analyzer_id: str) -> bool:
        """
        Delete analyzer via DELETE request.
        
        Args:
            analyzer_id: Analyzer to delete
            
        Returns:
            True if successful, False otherwise
        """
        span_name = "content_understanding.delete_analyzer"
        
        if OTEL_ENABLED and tracer:
            with tracer.start_as_current_span(span_name) as span:
                span.set_attribute("analyzer_id", analyzer_id)
                return self._delete_analyzer_impl(analyzer_id, span)
        else:
            return self._delete_analyzer_impl(analyzer_id, None)
    
    def _delete_analyzer_impl(self, analyzer_id: str, span=None) -> bool:
        """Internal implementation of delete_analyzer."""
        url = f"{self.endpoint}/contentunderstanding/analyzers/{analyzer_id}"
        params = {"api-version": self.api_version}
        headers = self._get_headers(include_content_type=False)
        
        response = requests.delete(url, params=params, headers=headers)
        
        if span:
            span.set_attribute("http.status_code", response.status_code)
        
        if response.status_code in [200, 204]:
            print(f"✅ Analyzer '{analyzer_id}' deleted successfully")
            if span:
                span.set_status(Status(StatusCode.OK))
            return True
        else:
            print(f"❌ Failed to delete analyzer: {response.status_code}")
            if span:
                span.set_status(Status(StatusCode.ERROR, f"HTTP {response.status_code}"))
            return False
