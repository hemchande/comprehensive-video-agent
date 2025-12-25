# Metric Discovery Prompt for Deep Research

## Overview

This document outlines the prompt structure used for LLM reasoning to discover metrics from user queries using web search and deep research.

## Prompt Structure

### Core Prompt Template

```
You are an expert sports biomechanics analyst specializing in {sport} technique analysis.

**TASK**: Analyze the user's request and research findings to determine what specific metrics should be tracked for performance analysis.

**USER REQUEST**: "{user_query}"

**TECHNIQUE**: {technique} (if provided)

**USER WANTS TO TRACK**: {track_keywords}

**USER WANTS TO IMPROVE**: {improve_keywords}

**RESEARCH FINDINGS FROM WEB SEARCH**:

[Research Source 1]: {query_1}
- {result_title_1}
  Summary: {result_content_1}...

[Research Source 2]: {query_2}
- {result_title_2}
  Summary: {result_content_2}...

**POTENTIALLY RELEVANT METRICS** (extracted from research):
{extracted_metrics_list}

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

**IMPORTANT**:
- Focus on metrics that can be measured from pose estimation data (keypoints, angles, velocities)
- Prioritize metrics directly related to the user's request
- Include safety-critical metrics (e.g., landing impact, joint alignment)
- Consider technique-specific requirements if technique is provided

Now analyze the user request and research findings to determine the optimal metrics to track.
```

## Example Prompt

### Input

**User Query**: "I want to track height and improve my landing technique"

**Technique**: "bb_back_handspring"

**Sport**: "gymnastics"

**Research Queries**:
1. "bb_back_handspring technique metrics and biomechanics"
2. "gymnastics landing technique improvement"
3. "back handspring height measurement"

**Web Search Results**:
- Source 1: "Biomechanics of back handspring technique" - discusses takeoff velocity, flight height, landing impact force
- Source 2: "Landing technique corrections in gymnastics" - covers landing knee bend, body alignment, impact absorption
- Source 3: "Height measurement in gymnastics skills" - explains vertical displacement, peak height, flight time

**Extracted Metrics**: height, velocity, force, angle, bend, landing, impact, flight, knee, alignment

### Generated Prompt

```
You are an expert sports biomechanics analyst specializing in gymnastics technique analysis.

**TASK**: Analyze the user's request and research findings to determine what specific metrics should be tracked for performance analysis.

**USER REQUEST**: "I want to track height and improve my landing technique"

**TECHNIQUE**: bb_back_handspring

**USER WANTS TO TRACK**: height

**USER WANTS TO IMPROVE**: landing technique

**RESEARCH FINDINGS FROM WEB SEARCH**:

**Research Source 1**: bb_back_handspring technique metrics and biomechanics
- Biomechanics of back handspring technique
  Summary: Research discusses key biomechanical factors including takeoff velocity, maximum flight height, and landing impact forces. Peak height is measured from takeoff to apex of flight...

**Research Source 2**: gymnastics landing technique improvement
- Landing technique corrections in gymnastics
  Summary: Analysis of common landing errors including excessive knee bend (>20°), poor body alignment, and insufficient impact absorption. Proper landing requires controlled descent with minimal knee flexion...

**Research Source 3**: back handspring height measurement
- Height measurement in gymnastics skills
  Summary: Methods for measuring vertical displacement include peak height calculation, flight time analysis, and takeoff velocity correlation. Peak height is critical for skill evaluation...

**POTENTIALLY RELEVANT METRICS** (extracted from research):
height, velocity, force, angle, bend, landing, impact, flight, knee, alignment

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

**IMPORTANT**:
- Focus on metrics that can be measured from pose estimation data (keypoints, angles, velocities)
- Prioritize metrics directly related to the user's request
- Include safety-critical metrics (e.g., landing impact, joint alignment)
- Consider technique-specific requirements if technique is provided

Now analyze the user request and research findings to determine the optimal metrics to track.
```

### Expected Output

```json
{
  "key_metrics": [
    {
      "metric_name": "height off floor",
      "priority": "high",
      "reasoning": "User explicitly requested to track height. Peak height is critical for back handspring evaluation and correlates with takeoff velocity and technique quality.",
      "measurement_method": "Calculate vertical displacement from lowest point (takeoff) to highest point (apex) using hip or center of mass keypoints"
    },
    {
      "metric_name": "landing bend angles",
      "priority": "high",
      "reasoning": "User wants to improve landing technique. Landing knee bend angle is safety-critical and technique-critical. Excessive bend (>20°) indicates poor landing control.",
      "measurement_method": "Calculate knee angle from hip-knee-ankle keypoints at landing impact frame"
    },
    {
      "metric_name": "impact force",
      "priority": "high",
      "reasoning": "Directly related to landing technique improvement. High impact forces indicate poor landing control and increased injury risk.",
      "measurement_method": "Estimate from vertical acceleration of center of mass during landing phase using F=ma"
    },
    {
      "metric_name": "landing body alignment",
      "priority": "medium",
      "reasoning": "Research shows poor alignment is a common landing error. Proper alignment reduces injury risk and improves technique score.",
      "measurement_method": "Calculate angle between vertical axis and body axis (shoulder-hip line) at landing"
    },
    {
      "metric_name": "takeoff velocity",
      "priority": "medium",
      "reasoning": "Correlates with height achieved. Understanding takeoff velocity helps diagnose height issues.",
      "measurement_method": "Calculate velocity of center of mass in vertical direction at takeoff frame"
    }
  ],
  "recommended_analysis": [
    "peak height analysis",
    "landing impact analysis",
    "landing technique evaluation",
    "takeoff to landing comparison"
  ],
  "summary": "For tracking height and improving landing technique in back handspring, prioritize: (1) height off floor (explicit request), (2) landing bend angles (safety-critical), (3) impact force (landing quality indicator). Also track landing alignment and takeoff velocity for comprehensive analysis."
}
```

## Key Components

### 1. Context Setting
- Role definition (expert biomechanics analyst)
- Sport/technique context
- Task definition

### 2. User Intent
- Original user query
- Parsed track/improve keywords
- Technique context

### 3. Research Evidence
- Web search results
- Extracted metrics from research
- Research source credibility

### 4. Task Instructions
- Analyze user intent
- Identify key metrics
- Prioritize metrics
- Provide reasoning

### 5. Output Format
- Structured JSON response
- Metric details (name, priority, reasoning, measurement)
- Recommended analysis types
- Summary

### 6. Constraints
- Focus on pose-estimatable metrics
- Prioritize user requests
- Include safety metrics
- Consider technique requirements

## Usage in Code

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

# Extract key metrics
key_metrics = research.get("key_metrics", [])

# Use in workflow
for metric in key_metrics:
    print(f"Track: {metric['metric_name']}")
    print(f"  Priority: {metric['priority']}")
    print(f"  Reasoning: {metric['reasoning']}")
```

## Benefits

1. **Research-Informed**: Uses web search to find relevant metrics
2. **User-Driven**: Prioritizes metrics based on user requests
3. **Reasoned**: LLM provides reasoning for each metric
4. **Structured**: JSON output for easy integration
5. **Comprehensive**: Considers biomechanics, safety, and technique

## Testing

Run the test script to see the prompt in action:

```bash
python test_deep_research_metrics.py \
  --query "I want to track height and improve my landing technique" \
  --technique "bb_back_handspring"
```

This will:
1. Generate research queries
2. Perform web search
3. Extract metrics
4. Generate LLM prompt
5. Show discovered metrics





