# Deep Research Integration with Reasoning Models

## Overview

The `cvMLAgent` now includes **deep research capabilities** using reasoning models (LLM) that enhance memory retrieval with web search and intelligent synthesis.

## Key Features

### 1. **Deep Research with Reasoning Models**

The `memory_integration.py` module now includes:

- **LLM-Based Reasoning**: Uses Gemini or OpenAI reasoning models to analyze technique standards
- **Web Search Integration**: Combines memory retrieval with web research via Tavily API
- **Intelligent Synthesis**: LLM synthesizes memory + web research into actionable insights

### 2. **Enhanced Memory Integration**

**Before** (Simple Retrieval):
```python
# Just retrieved standards from memory
comparison = memory.compare_to_standards(technique, metrics)
```

**After** (Deep Research):
```python
# Retrieves from memory + web search + LLM reasoning
comparison = memory.compare_to_standards(
    technique=technique,
    metrics=metrics,
    use_deep_research=True  # Enables deep research
)
```

### 3. **LLM-Generated Insights**

The enhanced comparison includes:

- **Root Cause Analysis**: Biomechanical explanations for each gap
- **Technique Errors**: Specific errors identified from metrics
- **Research Integration**: How web research relates to FIG standards
- **Actionable Recommendations**: Coaching cues with priorities

## Usage

### Basic Usage (with deep research)

```python
from memory_integration import MemoryIndexIntegration

# Initialize with deep research enabled
memory = MemoryIndexIntegration(
    use_deep_research=True,
    llm_instance=None,  # Will use Gemini/OpenAI if available
    reasoning_model="gemini-pro"  # or "gpt-4"
)

# Compare metrics with deep research
comparison = memory.compare_to_standards(
    technique="bb_back_handspring",
    metrics={
        "landing_knee_bend": 99.5,
        "knee_straightness": 0.28,
        "height_off_floor": 0.35
    },
    use_deep_research=True
)

# Access enhanced results
print(comparison["llm_insights"]["root_causes"])
print(comparison["llm_insights"]["recommendations"])
print(comparison["deep_research"]["web_search_results"])
```

### Deep Research on Technique

```python
# Perform comprehensive research
research = memory.deep_research_technique(
    technique="bb_back_handspring",
    user_requests=["landing bend angles", "knee straightness"]
)

# Access research components
memory_data = research["memory_retrieval"]  # FIG standards from memory
web_data = research["web_research"]  # Web search results
synthesis = research["llm_synthesis"]  # LLM synthesis
```

## Architecture

### Components

1. **MemoryIndexIntegration** (Enhanced)
   - Retrieves FIG standards from `videoAgent` memory indexes
   - Integrates with `DeepSearchReasoning` for web research
   - Uses LLM reasoning models for insight generation

2. **DeepSearchReasoning**
   - Performs web search via Tavily API
   - Generates research queries
   - Extracts insights from search results

3. **LLM Reasoning Models**
   - Gemini Pro (default)
   - OpenAI GPT-4
   - Vision-agents LLM instance (if available)

### Flow

```
User Request
    ↓
Memory Retrieval (FIG Standards)
    ↓
Deep Research (Web Search)
    ↓
LLM Synthesis (Reasoning Model)
    ↓
Enhanced Insights
```

## Configuration

### Environment Variables

Add to `.env` file:

```bash
# For Gemini reasoning model
GEMINI_API_KEY=your_gemini_api_key
# or
GOOGLE_AI_API_KEY=your_google_ai_api_key

# For OpenAI reasoning model
OPENAI_API_KEY=your_openai_api_key

# For web search (Tavily)
TAVILY_API_KEY=your_tavily_api_key
```

### Enable/Disable Deep Research

```python
# Enable deep research (default)
memory = MemoryIndexIntegration(use_deep_research=True)

# Disable deep research (fallback to simple retrieval)
memory = MemoryIndexIntegration(use_deep_research=False)
```

## Output Structure

### Enhanced Comparison Result

```python
{
    "all_met": False,
    "gaps": [...],
    "standards_checked": True,
    
    # NEW: Deep research data
    "deep_research": {
        "research_queries": [...],
        "web_search_results": [...],
        "standards": {...},
        "biomechanics": {...},
        "common_errors": [...],
        "key_metrics": [...]
    },
    
    # NEW: LLM-generated insights
    "llm_insights": {
        "root_causes": [
            {
                "metric": "landing_knee_bend",
                "root_cause": "Insufficient knee extension during flight",
                "biomechanical_explanation": "...",
                "correlation_with_other_metrics": "..."
            }
        ],
        "technique_errors": [
            "Early knee bend before landing",
            "Insufficient leg drive during takeoff"
        ],
        "research_insights": [
            "Research shows that landing with >20° knee bend increases injury risk"
        ],
        "recommendations": [
            {
                "priority": "high",
                "metric": "landing_knee_bend",
                "recommendation": "Focus on maintaining straight legs during flight",
                "coaching_cue": "Think 'stiff legs' during the entire flight"
            }
        ],
        "reasoning_summary": "Overall analysis..."
    }
}
```

## Benefits

1. **Research-Informed**: Analysis based on actual web research + memory standards
2. **Intelligent Reasoning**: LLM provides biomechanical explanations
3. **Actionable**: Specific coaching cues with priorities
4. **Comprehensive**: Combines memory retrieval + web search + LLM synthesis

## Dependencies

Install additional dependencies:

```bash
pip install google-generativeai openai tavily-python
```

Or use the updated `pyproject.toml`:

```bash
pip install -e .
```

## Example: Video Inference with Deep Research

```python
from infer_video import VideoInference

# Initialize with deep research enabled
inference = VideoInference(
    use_deep_search=True,
    use_llm_reasoning=True,
    llm_instance=None  # Will auto-detect Gemini/OpenAI
)

# Analyze video - deep research happens automatically
results = inference.analyze_video(
    video_path="video.mp4",
    technique="bb_back_handspring",
    user_requests=[
        "track height off floor",
        "impact force",
        "landing bend angles"
    ]
)

# Access deep research insights
comparison = results["standards_comparison"]
llm_insights = comparison.get("llm_insights", {})
print("Root Causes:", llm_insights.get("root_causes", []))
print("Recommendations:", llm_insights.get("recommendations", []))
```

## Notes

- Deep research requires API keys (Gemini/OpenAI for reasoning, Tavily for web search)
- Falls back gracefully if APIs are unavailable
- LLM reasoning uses lower temperature (0.3) for focused analysis
- Web search is rate-limited (3 queries per technique to avoid limits)






