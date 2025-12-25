# Web Search Implementation

## Overview

The deep research system uses **Tavily API** for web search to discover technique standards, biomechanics, and relevant metrics.

## Technology Stack

### Tavily API

**What is Tavily?**
- Tavily is an AI-powered search API designed for research and information retrieval
- Provides structured search results with content summaries
- Optimized for research queries and technical content

**Installation:**
```bash
pip install tavily-python
```

**API Key:**
- Set `TAVILY_API_KEY` in `.env` file
- Get API key from: https://tavily.com

## Implementation Flow

### 1. Initialization

```python
from tavily import TavilyClient

# Initialize Tavily client
tavily_api_key = os.getenv("TAVILY_API_KEY")
self.tavily_client = TavilyClient(api_key=tavily_api_key)
```

**Location:** `deep_search_reasoning.py` → `_initialize_search()`

### 2. Query Generation

The system automatically generates research queries based on:
- Technique name (e.g., "bb_back_handspring")
- Sport name (e.g., "gymnastics")
- User requests (e.g., "track height", "improve landing")

**Query Examples:**
```python
queries = [
    "gymnastics bb_back_handspring proper technique standards",
    "gymnastics bb_back_handspring biomechanics key metrics",
    "gymnastics bb_back_handspring common errors corrections",
    "gymnastics bb_back_handspring height analysis",  # From user request
    "gymnastics bb_back_handspring landing analysis"  # From user request
]
```

**Location:** `deep_search_reasoning.py` → `_generate_research_queries()`

### 3. Web Search Execution

```python
# Perform web search for each query
for query in queries[:3]:  # Limit to 3 queries to avoid rate limits
    results = self.tavily_client.search(
        query=query,
        search_depth="advanced",  # Deep search mode
        max_results=5  # Top 5 results per query
    )
    web_search_results.extend(results.get("results", []))
```

**Search Parameters:**
- `query`: The search query string
- `search_depth`: "advanced" for comprehensive results
- `max_results`: Number of results per query (default: 5)

**Location:** `deep_search_reasoning.py` → `research_technique()`

### 4. Search Results Structure

Each search result contains:
```python
{
    "title": "Article Title",
    "url": "https://example.com/article",
    "content": "Article content summary...",
    "score": 0.95,  # Relevance score
    "published_date": "2024-01-01"
}
```

**Example Results:**
```python
[
    {
        "title": "Biomechanics of back handspring technique",
        "url": "https://sites.utexas.edu/neptune/files/2025/02/sb2312.pdf",
        "content": "Research discusses key biomechanical factors including takeoff velocity, maximum flight height, and landing impact forces..."
    },
    {
        "title": "Landing technique corrections in gymnastics",
        "url": "https://shiftmovementscience.com/safergymnastisclandings/",
        "content": "Analysis of landing errors including excessive knee bend, poor body alignment, and insufficient impact absorption..."
    }
]
```

### 5. Insight Extraction

After search, the system extracts insights:

```python
def _extract_insights(self, research_findings):
    """Extract metrics and insights from search results"""
    insights = {
        "key_metrics": []
    }
    
    # Look for metric keywords in search results
    metric_keywords = ["angle", "height", "velocity", "force", "rotation", "bend"]
    
    for result in research_findings["web_search_results"]:
        content = result.get("content", "").lower()
        for keyword in metric_keywords:
            if keyword in content:
                insights["key_metrics"].append(keyword)
    
    return insights
```

**Location:** `deep_search_reasoning.py` → `_extract_insights()`

### 6. LLM Synthesis (Optional)

If LLM is available, search results are synthesized:

```python
def _synthesize_with_llm(self, research_findings):
    """Use LLM to synthesize research findings"""
    # Build prompt with search results
    search_results_text = "\n\n".join([
        f"**{r.get('title')}**\n{r.get('content', '')[:500]}"
        for r in research_findings["web_search_results"][:5]
    ])
    
    prompt = f"""Based on the following research about {technique}, extract:
    1. Key metrics that should be measured
    2. Standard values or ranges
    3. Common errors
    4. Recommended analysis approach
    
    Research Results:
    {search_results_text}
    """
    
    # Call LLM (Gemini or OpenAI)
    response = llm.generate_content(prompt)
    
    # Parse structured response
    return parse_llm_response(response)
```

**Location:** `deep_search_reasoning.py` → `_synthesize_with_llm()`

## Complete Flow Diagram

```
User Request
    ↓
Generate Research Queries
    ↓
┌─────────────────────────┐
│  Tavily API Search      │
│  - Query 1              │
│  - Query 2              │
│  - Query 3              │
└─────────────────────────┘
    ↓
Web Search Results
    ↓
Extract Insights
    ↓
LLM Synthesis (Optional)
    ↓
Final Research Findings
    ↓
Metric Discovery
```

## Code Example

```python
from deep_search_reasoning import DeepSearchReasoning

# Initialize
deep_search = DeepSearchReasoning()

# Research technique
research = deep_search.research_technique(
    technique="bb_back_handspring",
    sport="gymnastics",
    user_requests=["track height", "improve landing"]
)

# Access results
print(f"Queries: {research['research_queries']}")
print(f"Results: {len(research['web_search_results'])} found")
print(f"Key Metrics: {research['key_metrics']}")

# Example output:
# Queries: [
#   "gymnastics bb_back_handspring proper technique standards",
#   "gymnastics bb_back_handspring biomechanics key metrics",
#   ...
# ]
# Results: 15 found
# Key Metrics: ['height', 'velocity', 'force', 'angle', 'bend', ...]
```

## Search Configuration

### Rate Limiting

- **Query Limit**: 3 queries per research call (to avoid rate limits)
- **Results per Query**: 5 results maximum
- **Total Results**: Up to 15 results per research call

### Search Depth

- **Mode**: "advanced" - Comprehensive search with multiple sources
- **Sources**: Academic papers, technical articles, biomechanics research

### Query Optimization

Queries are optimized for:
1. **Technique-specific**: Includes technique name
2. **Sport context**: Includes sport name
3. **User intent**: Includes user request keywords
4. **Research focus**: Targets standards, biomechanics, errors

## Error Handling

```python
try:
    results = self.tavily_client.search(
        query=query,
        search_depth="advanced",
        max_results=5
    )
    research_findings["web_search_results"].extend(results.get("results", []))
except Exception as e:
    logger.warning(f"⚠️  Search failed for '{query}': {e}")
    # Continue with other queries
```

## Fallback Behavior

If Tavily is unavailable:
1. **No API Key**: Logs warning, continues without web search
2. **Import Error**: Falls back to rule-based metric extraction
3. **Search Failure**: Continues with other queries, uses available results

## Testing

Test web search:

```python
# Test script
python test_deep_research_metrics.py \
  --query "I want to track height and improve my landing technique" \
  --technique "bb_back_handspring"
```

**Expected Output:**
```
🔍 Searching: "bb_back_handspring technique metrics and biomechanics"
   ✅ Found 5 results
      1. The relationship between back handspring step out...
      2. [PDF] COMPARISON OF BACK HANDSPRING TECHNIQUE...

🔍 Searching: "bb_back_handspring performance analysis key metrics"
   ✅ Found 5 results
      ...

🔍 Searching: "gymnastics height and improve my landing technique measurement metrics"
   ✅ Found 5 results
      ...
```

## API Key Setup

1. **Get Tavily API Key:**
   - Visit: https://tavily.com
   - Sign up for account
   - Get API key from dashboard

2. **Add to .env:**
   ```bash
   TAVILY_API_KEY=your_api_key_here
   ```

3. **Verify:**
   ```python
   from deep_search_reasoning import DeepSearchReasoning
   ds = DeepSearchReasoning()
   print(f"Tavily available: {ds.tavily_client is not None}")
   ```

## Benefits

1. **Research-Informed**: Uses real research papers and articles
2. **Up-to-Date**: Latest technique standards and biomechanics
3. **Comprehensive**: Multiple sources per query
4. **Structured**: Clean API with consistent results
5. **Fast**: Optimized for research queries

## Limitations

1. **Rate Limits**: Limited to 3 queries per call
2. **API Dependency**: Requires internet connection and API key
3. **Cost**: Tavily API may have usage limits/costs
4. **Result Quality**: Depends on web content quality

## Alternative Search Options

If Tavily is unavailable, could use:
- **Google Custom Search API**
- **SerpAPI**
- **Bing Search API**
- **DuckDuckGo API**

Current implementation uses Tavily for its research-focused design and structured results.





