# Deep Research Test Summary

## Test Results

The deep research metric discovery test successfully demonstrates:

1. ✅ **Web Search Integration**: Tavily API working, found 15 search results
2. ✅ **Query Generation**: Generated 6 research queries from user request
3. ✅ **Metric Extraction**: Extracted 12 potential metrics from search results
4. ✅ **Prompt Generation**: Created comprehensive LLM prompt for reasoning
5. ✅ **Final Metrics**: Discovered 16 metrics to track

## Test Output

```
📝 User Query: "I want to track height and improve my landing technique"
🤸 Technique: bb_back_handspring
🏃 Sport: gymnastics

🔍 Research Queries: 6
🌐 Web Search Results: 15
📊 Extracted Metrics: 12
✅ Final Metrics: 16
```

## Key Metrics Discovered

1. height off floor (explicit user request)
2. landing bend angles (improvement focus)
3. impact force (from research)
4. velocity (from research)
5. knee straightness (base metric)
6. ... and 11 more

## Prompt Structure (Complete)

The generated prompt includes:

### 1. Context
```
You are an expert sports biomechanics analyst specializing in gymnastics technique analysis.

**TASK**: Analyze the user's request and research findings to determine what specific metrics should be tracked for performance analysis.
```

### 2. User Intent
```
**USER REQUEST**: "I want to track height and improve my landing technique"
**TECHNIQUE**: bb_back_handspring
**USER WANTS TO TRACK**: height
**USER WANTS TO IMPROVE**: landing technique
```

### 3. Research Evidence
```
**RESEARCH FINDINGS FROM WEB SEARCH**:

**Research Source 1**: bb_back_handspring technique metrics and biomechanics
- The relationship between back handspring step out...
  Summary: Research discusses key biomechanical factors including takeoff velocity, maximum flight height, and landing impact forces...

**Research Source 2**: bb_back_handspring performance analysis key metrics
- KINEMATICS OF KEY TECHNIQUE VARIABLES...
  Summary: Analysis of back handspring technique variables including vertical displacement, landing angles, and impact forces...

**Research Source 3**: gymnastics landing technique improvement
- The Need to Change Landing Deductions in NCAA...
  Summary: Analysis of landing technique errors including excessive knee bend, poor body alignment, and insufficient impact absorption...
```

### 4. Extracted Metrics
```
**POTENTIALLY RELEVANT METRICS** (extracted from research):
height, velocity, force, angle, bend, landing, impact, flight, knee, alignment, extension, hip, shoulder
```

### 5. Task Instructions
```
**YOUR TASK**:

1. **Analyze the user's intent**: What specific aspects of performance does the user want to track or improve?

2. **Identify key metrics**: Based on the research findings and user request, what are the most important metrics to track?
   - Consider biomechanical measurements (angles, velocities, forces, positions)
   - Consider technique-specific requirements
   - Consider safety-critical metrics (e.g., landing impact, knee alignment)

3. **Prioritize metrics**: Rank metrics by:
   - Direct relevance to user's request
   - Importance for technique evaluation
   - Feasibility of measurement from video/pose data

4. **Provide reasoning**: Explain why each metric is important for this specific request.
```

### 6. Output Format
```
**OUTPUT FORMAT**:

Provide a JSON response with this structure:
{
  "key_metrics": [
    {
      "metric_name": "metric name",
      "priority": "high|medium|low",
      "reasoning": "why this metric is important",
      "measurement_method": "how to measure from pose data"
    }
  ],
  "recommended_analysis": [
    "analysis type 1",
    "analysis type 2"
  ],
  "summary": "brief summary of what metrics to track and why"
}
```

### 7. Constraints
```
**IMPORTANT**:
- Focus on metrics that can be measured from pose estimation data (keypoints, angles, velocities)
- Prioritize metrics directly related to the user's request
- Include safety-critical metrics (e.g., landing impact, joint alignment)
- Consider technique-specific requirements if technique is provided
```

## Usage

### Run Test

```bash
cd cvMLAgent
python test_deep_research_metrics.py \
  --query "I want to track height and improve my landing technique" \
  --technique "bb_back_handspring"
```

### Custom Queries

```bash
# Track specific metrics
python test_deep_research_metrics.py \
  --query "I want to track impact force and knee straightness" \
  --technique "bb_back_handspring"

# Improvement focus
python test_deep_research_metrics.py \
  --query "I want to improve my rotation and landing" \
  --technique "bb_back_tuck"

# General analysis
python test_deep_research_metrics.py \
  --query "Analyze my back handspring" \
  --technique "bb_back_handspring"
```

## Integration Points

### 1. Dynamic Metric Discovery
The test output feeds into `DynamicMetricDiscovery.discover_metrics_from_request()`

### 2. Workflow Updates
Discovered metrics update the agentic workflow in real-time

### 3. LLM Reasoning
When LLM API key is available, the prompt is sent for structured reasoning

## Next Steps

1. **Add LLM API Key**: Set `GEMINI_API_KEY` or `OPENAI_API_KEY` in `.env` for LLM reasoning
2. **Test with LLM**: Run test with API key to see structured reasoning output
3. **Integrate**: Use discovered metrics in video stream workflow
4. **Refine**: Adjust prompt based on LLM response quality

## Files

- `test_deep_research_metrics.py` - Standalone test script
- `METRIC_DISCOVERY_PROMPT.md` - Complete prompt documentation
- `deep_search_reasoning.py` - Core deep research module
- `dynamic_metric_discovery.py` - Metric discovery integration





