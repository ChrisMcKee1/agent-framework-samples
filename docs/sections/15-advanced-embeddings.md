# Task 15: Advanced Embeddings & Vector Stores

**Purpose**: Advanced embeddings techniques that extend the automatic vector store capabilities covered in [Task 11 (File Search)](11-file-search.md) and vector search integration in [Task 10 (Azure AI Search)](10-azure-ai-search.md). This guide focuses on manual embeddings generation, model selection, semantic chunking strategies, and quality optimization.

**Prerequisites**:
- Complete [Task 11 (File Search)](11-file-search.md) - Understanding automatic embeddings and vector stores
- Complete [Task 10 (Azure AI Search)](10-azure-ai-search.md) - Understanding vector search integration
- Azure OpenAI resource with embedding model deployment (text-embedding-3-large, text-embedding-3-small, or ada-002)

**Key Concepts**:
- **Manual Embeddings**: Generate embeddings programmatically via Azure OpenAI API (bypassing File Search auto-embedding)
- **Model Selection**: Choose optimal embedding model for cost/performance/quality tradeoffs
- **Semantic Chunking**: Advanced chunking strategies beyond default 800/400 token strategy
- **Cross-Domain Usage**: Reuse embeddings across multiple vector stores and agents
- **Quality Metrics**: Evaluate and debug retrieval performance using cosine similarity

---

## 1. Manual Embeddings Generation

File Search (Task 11) automatically generates embeddings when files are uploaded. For custom workflows, you can generate embeddings directly via the Azure OpenAI Embeddings API.

### When to Use Manual Embeddings

**Use Cases**:
- **Non-file content**: Generate embeddings for queries, metadata, or dynamic text
- **Custom workflows**: Pre-generate embeddings for batch processing or caching
- **Cross-platform compatibility**: Share embeddings between Azure AI Search and File Search
- **Dimension control**: Use custom dimensions for cost/storage optimization

**NOT recommended for**:
- Simple file-based RAG (use File Search automatic embeddings)
- Default 256-dimension embeddings (File Search handles this automatically)

### C# Implementation: Azure OpenAI Embeddings API

**NuGet Packages**:
```bash
dotnet add package Azure.AI.OpenAI --version 2.1.0
dotnet add package Azure.Identity
```

**Basic Manual Embedding**:
```csharp
using Azure.AI.OpenAI;
using Azure.Identity;
using OpenAI.Embeddings;

// Create Azure OpenAI client
var endpoint = new Uri("https://YOUR-RESOURCE.openai.azure.com");
var credential = new DefaultAzureCredential();
var openAIClient = new AzureOpenAIClient(endpoint, credential);

// Get embedding client for specific model deployment
var embeddingClient = openAIClient.GetEmbeddingClient("text-embedding-3-large");

// Generate embedding for single input
string input = "Azure AI Foundry enables enterprise AI applications";
OpenAIEmbedding embedding = embeddingClient.GenerateEmbedding(input);
ReadOnlyMemory<float> vector = embedding.ToFloats();

Console.WriteLine($"Generated {vector.Length}-dimensional embedding");
// Output: Generated 3072-dimensional embedding
```

### Batch Embeddings for Multiple Inputs

**Generate embeddings for multiple texts in a single API call**:
```csharp
var inputs = new[]
{
    "Azure AI Foundry provides enterprise AI capabilities",
    "File Search uses automatic embeddings for vector stores",
    "Azure OpenAI embeddings support 8,192 token inputs"
};

// Generate batch embeddings (max 2,048 inputs per request)
GeneratedEmbeddingCollection embeddings = embeddingClient.GenerateEmbeddings(inputs);

foreach (var (input, embedding) in inputs.Zip(embeddings))
{
    ReadOnlyMemory<float> vector = embedding.ToFloats();
    Console.WriteLine($"Input: {input.Substring(0, 30)}... -> {vector.Length}D embedding");
}

// Output usage statistics
Console.WriteLine($"Prompt tokens: {embeddings.Usage.InputTokenCount}");
Console.WriteLine($"Total tokens: {embeddings.Usage.TotalTokenCount}");
```

**Best Practices**:
- **Max batch size**: 2,048 inputs per API call ([Microsoft Docs](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/models#embeddings))
- **Max input tokens**: 8,192 tokens per input (all models: text-embedding-3-large, text-embedding-3-small, ada-002)
- **Token quotas**: Default 350K TPM (tokens per minute) for text-embedding-3 models
- **Batching efficiency**: Batch multiple inputs to reduce API calls and latency

### Input Types: DOCUMENT vs. QUERY

Some embedding models support input type optimization for retrieval accuracy:

**DOCUMENT Type (for indexing)**:
```csharp
using Azure;
using Azure.AI.Foundry.Models; // Azure AI Foundry Models SDK

var embeddingsClient = new EmbeddingsClient(
    new Uri("https://YOUR-PROJECT.services.ai.azure.com/api/projects/YOUR-PROJECT"),
    new DefaultAzureCredential()
);

var documentOptions = new EmbeddingsOptions()
{
    Input = { "Azure AI Foundry enables agents with function calling" },
    InputType = EmbeddingInputType.DOCUMENT,
    Model = "text-embedding-3-small"
};

Response<EmbeddingsResult> response = embeddingsClient.Embed(documentOptions);
```

**QUERY Type (for search)**:
```csharp
var queryOptions = new EmbeddingsOptions()
{
    Input = { "How do I use function calling with agents?" },
    InputType = EmbeddingInputType.QUERY,
    Model = "text-embedding-3-small"
};

Response<EmbeddingsResult> queryResponse = embeddingsClient.Embed(queryOptions);
```

**Note**: Not all embedding models support `InputType` (returns 422 error if unsupported). Text-embedding-3 models support this; ada-002 does not.

---

## 2. Embedding Model Comparison & Selection

### Available Models

| Model | Output Dimensions | Max Input Tokens | MIRACL Avg | MTEB Avg | Use Case |
|-------|-------------------|------------------|------------|----------|----------|
| `text-embedding-3-large` | 3,072 | 8,192 | 54.9 | 64.6 | Highest quality retrieval |
| `text-embedding-3-small` | 1,536 | 8,192 | 44.0 | 62.3 | Balanced quality/cost |
| `text-embedding-ada-002` | 1,536 | 8,192 | 31.4 | 61.0 | Legacy compatibility |

**Benchmark Sources**: [MIRACL](https://github.com/project-miracl/miracl) (multi-language retrieval), [MTEB](https://github.com/embeddings-benchmark/mteb) (English tasks). [Microsoft Docs Reference](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/models#embeddings).

### Custom Dimensions

Text-embedding-3 models support reducing dimensions via the `dimensions` parameter:

**Example: Generate 1024-dimension embeddings**:
```csharp
var customDimensionsOptions = new EmbeddingsOptions()
{
    Input = { "Custom dimension embeddings for cost optimization" },
    Model = "text-embedding-3-large",
    Dimensions = 1024 // Reduce from default 3,072 to 1,024
};

Response<EmbeddingsResult> response = embeddingsClient.Embed(customDimensionsOptions);
```

**Tradeoffs**:
- **Lower dimensions**: Reduced storage cost, faster similarity computation, slightly lower retrieval quality
- **Higher dimensions**: Higher storage cost, slower similarity computation, highest retrieval quality
- **Benchmark**: Even at 1,536 dimensions (same as ada-002), text-embedding-3 models outperform ada-002 ([Microsoft Docs](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/models#embeddings))

### Model Selection Guidance

**Choose `text-embedding-3-large` when**:
- **Highest retrieval quality**: Mission-critical search accuracy (medical, legal, financial)
- **Multi-language content**: Superior MIRACL performance (54.9 vs. 44.0 for text-embedding-3-small)
- **Budget allows**: Higher cost per token acceptable for quality gains

**Choose `text-embedding-3-small` when**:
- **Balanced performance**: Good retrieval quality at lower cost (44.0 MIRACL, 62.3 MTEB)
- **Cost optimization**: 50% fewer dimensions than text-embedding-3-large (1,536 vs. 3,072)
- **Faster processing**: Smaller vectors enable faster similarity computation

**Choose `text-embedding-ada-002` when**:
- **Legacy compatibility**: Existing vector stores built with ada-002 (cannot migrate between models)
- **English-only content**: Maintains English performance (61.0 MTEB) but lower multi-language (31.4 MIRACL)

**Migration Constraint**: Cannot upgrade between embedding models. Migrating from ada-002 to text-embedding-3-large requires regenerating all embeddings ([Microsoft Docs](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/models#embeddings)).

---

## 3. Semantic Chunking Strategies

File Search (Task 11) uses automatic chunking (800 tokens, 400 overlap). For advanced scenarios, implement custom chunking strategies.

### Chunking Strategy Comparison

| Strategy | Semantic Coherence | Implementation Cost | Processing Cost | Use Case |
|----------|-------------------|---------------------|-----------------|----------|
| **Fixed-size** | Low | Low | Low | Logs, data without semantic structure |
| **Sentence-based** | Medium | Low | Low | Prose, full sentences |
| **Paragraph-based** | High | Medium | Medium | Documents with natural paragraph boundaries |
| **Document structure-aware** | Highest | High | Medium | Markdown, HTML with headers/sections |
| **Semantic (topic-based)** | Highest | High | High | Complex documents requiring topic analysis |

**Source**: [Microsoft Learn - RAG Chunking Strategies](https://learn.microsoft.com/en-us/azure/databricks/generative-ai/tutorials/ai-cookbook/quality-data-pipeline-rag#chunking)

### Sentence-Based Chunking

**Tools**: [spaCy sentence tokenizer](https://spacy.io/api/tokenizer), [LangChain RecursiveCharacterTextSplitter](https://python.langchain.com/docs/how_to/recursive_text_splitter/)

**Example using LangChain (Python)**:
```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,        # Characters per chunk
    chunk_overlap=200,      # Overlap between chunks
    length_function=len,
    is_separator_regex=False
)

chunks = text_splitter.split_text(document_text)
```

**C# Alternative**: Use `TextSplitSkill` in Azure AI Search for indexer-based pipelines ([Microsoft Docs](https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-textsplit)).

### Document Structure-Aware Chunking

**Azure AI Document Intelligence Layout Model**:

The Layout model extracts document structure (headings, paragraphs, tables) in Markdown format, enabling semantic chunking.

**Benefits**:
- **Simplified processing**: Single API call for PDFs, images, Office files, HTML
- **Scalability**: 309 printed + 12 handwritten languages
- **LLM compatibility**: Markdown output integrates seamlessly with agents

**Example using Document Intelligence Studio**:
```csharp
// Use Document Layout skill in Azure AI Search skillset
// See: https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-document-intelligence-layout

var documentLayoutSkill = new DocumentIntelligenceLayoutSkill
{
    Context = "/document",
    Inputs = { new InputFieldMappingEntry("file_data") },
    Outputs = 
    { 
        new OutputFieldMappingEntry("markdown_content"),
        new OutputFieldMappingEntry("headings")
    }
};

// Combine with Text Split skill for chunking by markdown section
var textSplitSkill = new SplitSkill
{
    Context = "/document/markdown_content",
    TextSplitMode = TextSplitMode.Pages,
    MaximumPageLength = 800, // Chunk size
    PageOverlapLength = 400  // Overlap
};
```

**Use Cases**:
- **Structured documents**: Technical documentation, contracts, reports with headers
- **Table preservation**: Maintain table structure in Markdown for LLM understanding
- **Section-level chunking**: Split by semantic sections (H1, H2, H3 boundaries)

### Chunk Size Optimization

**Guidelines**:
- **Small chunks (200-400 tokens)**: Focus on specific details, lose surrounding context
- **Medium chunks (800-1,200 tokens)**: Balance detail and context (File Search default: 800)
- **Large chunks (1,500-2,000 tokens)**: Capture broad context, may include irrelevant info

**Overlap Recommendations**:
- **10-15% overlap**: Preserve context across chunks (e.g., 800 tokens with 100-120 overlap)
- **File Search default**: 400 token overlap (50% of 800 token chunk size)

**Validation**:
- Use [ChunkViz](https://chunkviz.up.railway.app/) to visualize chunking strategies
- Experiment with chunk size and overlap for your specific document types

---

## 4. Cross-Domain Embeddings

### Sharing Embeddings Across Vector Stores

**Scenario**: Generate embeddings once, use in multiple vector stores or Azure AI Search indexes.

**Benefits**:
- **Cost reduction**: Avoid re-generating embeddings for the same content
- **Consistency**: Ensure identical embeddings across different retrieval systems
- **Performance**: Pre-compute embeddings for frequently accessed content

**Example: Store embeddings in both File Search and Azure AI Search**:
```csharp
// 1. Generate embedding manually
var embeddingClient = openAIClient.GetEmbeddingClient("text-embedding-3-large");
string content = "Azure AI Foundry agent documentation";
OpenAIEmbedding embedding = embeddingClient.GenerateEmbedding(content);
float[] vector = embedding.ToFloats().ToArray();

// 2. Upload file to File Search vector store with pre-generated embedding
// (Note: File Search auto-generates embeddings, but you can use the same vector for Azure AI Search)

// 3. Index document in Azure AI Search with the same embedding
var searchDocument = new
{
    id = "doc-001",
    content = content,
    contentVector = vector // Same 3,072D vector
};

// Use Azure.Search.Documents SDK to upload document
// See: https://learn.microsoft.com/en-us/azure/search/search-howto-dotnet-sdk
```

**Constraint**: Embeddings are **not** transferable between models (text-embedding-3-large vs. ada-002). Must use same model for all vector stores.

### Embedding Reuse Patterns

**Pattern 1: Embedding Cache**:
```csharp
// Cache embeddings in Redis or Azure Cache for Redis
public async Task<float[]> GetOrGenerateEmbeddingAsync(string text, string model)
{
    string cacheKey = $"embedding:{model}:{ComputeHash(text)}";
    
    // Check cache first
    string? cachedEmbedding = await cache.GetStringAsync(cacheKey);
    if (cachedEmbedding != null)
    {
        return JsonSerializer.Deserialize<float[]>(cachedEmbedding)!;
    }
    
    // Generate and cache embedding
    var embeddingClient = openAIClient.GetEmbeddingClient(model);
    OpenAIEmbedding embedding = embeddingClient.GenerateEmbedding(text);
    float[] vector = embedding.ToFloats().ToArray();
    
    await cache.SetStringAsync(cacheKey, JsonSerializer.Serialize(vector), 
        new DistributedCacheEntryOptions { AbsoluteExpirationRelativeToNow = TimeSpan.FromDays(7) });
    
    return vector;
}
```

**Pattern 2: Pre-Compute Embeddings for Static Content**:
- Generate embeddings during build/deployment for documentation, FAQs, product catalogs
- Store embeddings in Azure Blob Storage or Cosmos DB
- Load pre-computed embeddings at runtime to avoid API calls

---

## 5. Embedding Quality & Evaluation

### Cosine Similarity Calculation

**C# Implementation**:
```csharp
public static float CosineSimilarity(ReadOnlyMemory<float> vectorA, ReadOnlyMemory<float> vectorB)
{
    if (vectorA.Length != vectorB.Length)
        throw new ArgumentException("Vectors must have the same dimensions");

    var spanA = vectorA.Span;
    var spanB = vectorB.Span;

    float dotProduct = 0f;
    float magnitudeA = 0f;
    float magnitudeB = 0f;

    for (int i = 0; i < spanA.Length; i++)
    {
        dotProduct += spanA[i] * spanB[i];
        magnitudeA += spanA[i] * spanA[i];
        magnitudeB += spanB[i] * spanB[i];
    }

    return dotProduct / (MathF.Sqrt(magnitudeA) * MathF.Sqrt(magnitudeB));
}

// Usage
var query = "How do I use Azure AI Foundry agents?";
var doc1 = "Azure AI Foundry provides agent capabilities for enterprise AI";
var doc2 = "Python is a popular programming language";

var queryEmbedding = embeddingClient.GenerateEmbedding(query);
var doc1Embedding = embeddingClient.GenerateEmbedding(doc1);
var doc2Embedding = embeddingClient.GenerateEmbedding(doc2);

float similarity1 = CosineSimilarity(queryEmbedding.ToFloats(), doc1Embedding.ToFloats());
float similarity2 = CosineSimilarity(queryEmbedding.ToFloats(), doc2Embedding.ToFloats());

Console.WriteLine($"Query vs Doc1: {similarity1:F4}"); // Higher similarity (e.g., 0.85)
Console.WriteLine($"Query vs Doc2: {similarity2:F4}"); // Lower similarity (e.g., 0.32)
```

### Debugging Poor Retrieval Results

**Common Issues**:

1. **Wrong embedding model**: Ensure query and documents use same model (cannot mix text-embedding-3-large with ada-002)
2. **Insufficient chunk overlap**: Increase overlap (e.g., from 10% to 50%) if context is lost
3. **Chunk size mismatch**: Too small (lose context) or too large (dilute relevance)
4. **Input token truncation**: Ensure inputs < 8,192 tokens (truncated content produces incomplete embeddings)
5. **Semantic mismatch**: Query phrasing differs significantly from document phrasing

**Diagnostic Steps**:
```csharp
// 1. Verify embedding dimensions match
Console.WriteLine($"Query embedding: {queryEmbedding.ToFloats().Length}D");
Console.WriteLine($"Document embedding: {docEmbedding.ToFloats().Length}D");

// 2. Check cosine similarity distribution
var similarities = documents.Select(doc => 
    CosineSimilarity(queryEmbedding.ToFloats(), doc.Embedding.ToFloats())
).OrderByDescending(s => s).ToList();

Console.WriteLine($"Top similarity: {similarities.First():F4}");
Console.WriteLine($"Median similarity: {similarities[similarities.Count / 2]:F4}");
Console.WriteLine($"Bottom similarity: {similarities.Last():F4}");

// 3. Visualize embeddings (reduce to 2D using t-SNE for plotting)
// See: https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-generate-embeddings#choose-an-embedding-model
```

### Evaluation Frameworks

**Benchmarks**:
- **MIRACL**: Multi-language retrieval performance ([GitHub](https://github.com/project-miracl/miracl))
- **MTEB**: English task performance ([GitHub](https://github.com/embeddings-benchmark/mteb))

**Custom Evaluation**:
1. Create a labeled test set (query → expected document pairs)
2. Compute retrieval accuracy (Precision@K, Recall@K, NDCG)
3. Iterate on chunking strategy, model selection, and chunk size

---

## Best Practices

### 1. Manual Embeddings

- **Batch API calls**: Group up to 2,048 inputs per request to reduce latency
- **Token management**: Verify inputs < 8,192 tokens before generating embeddings
- **Error handling**: Handle 422 errors for unsupported features (e.g., `dimensions` with ada-002)

### 2. Model Selection

- **Default choice**: text-embedding-3-large for highest quality retrieval
- **Cost optimization**: Use text-embedding-3-small or custom dimensions for large-scale applications
- **Migration planning**: Cannot upgrade between models; plan model choice carefully before generating embeddings

### 3. Chunking

- **Start with defaults**: 800 tokens, 400 overlap (File Search default) for most documents
- **Semantic coherence**: Use document structure (headers, paragraphs) for complex documents
- **Iterate and validate**: Experiment with chunk size and overlap using test queries

### 4. Cross-Domain Usage

- **Cache embeddings**: Store frequently used embeddings in Redis for fast retrieval
- **Consistent models**: Use same embedding model across all vector stores and indexes
- **Pre-compute static content**: Generate embeddings during build/deployment for documentation

### 5. Quality Evaluation

- **Monitor similarity scores**: Log cosine similarity for top-K retrieved documents
- **Validate retrieval accuracy**: Use labeled test sets to measure Precision@K and Recall@K
- **Debug systematically**: Check model consistency, chunk size, overlap, and input truncation

---

## When to Use Manual Embeddings vs. File Search

| Feature | File Search (Task 11) | Manual Embeddings (This Task) |
|---------|----------------------|------------------------------|
| **Use Case** | File-based RAG (PDFs, docs, images) | Custom workflows, non-file content |
| **Embedding Generation** | Automatic (text-embedding-3-large, 256D) | Programmatic (any model, any dimensions) |
| **Chunking** | Automatic (800 tokens, 400 overlap) | Custom (sentence, paragraph, semantic) |
| **Cost** | Included in vector store pricing | Pay per API call (TPM quotas) |
| **Flexibility** | Low (fixed model, fixed dimensions) | High (model selection, custom dimensions) |
| **Complexity** | Low (single API call) | High (manual chunking, embedding generation) |

**Recommendation**:
- **Use File Search** for standard file-based RAG (PDFs, docs, images) with automatic embeddings
- **Use Manual Embeddings** for custom workflows (query embeddings, metadata embeddings, cross-platform compatibility, dimension optimization)

---

## References

- [Azure OpenAI Embeddings API - Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/embeddings)
- [Embedding Models Comparison - Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/models#embeddings)
- [Chunking Strategies for RAG - Microsoft Learn](https://learn.microsoft.com/en-us/azure/databricks/generative-ai/tutorials/ai-cookbook/quality-data-pipeline-rag#chunking)
- [Document Intelligence Semantic Chunking - Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/concept/retrieval-augmented-generation)
- [Azure AI Search Vector Search - Microsoft Learn](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents)
- [MIRACL Benchmark](https://github.com/project-miracl/miracl)
- [MTEB Benchmark](https://github.com/embeddings-benchmark/mteb)
