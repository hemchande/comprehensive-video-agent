# Reasoning Flow Design: Deep Search → Tool Planning

## Overview

The enhanced agent uses a **reasoning-first** approach:
1. **Deep Search**: Research what constitutes good technique
2. **Reasoning**: Determine what data/metrics are needed
3. **Planning**: Map required data → CV tools
4. **Execution**: Run tools in optimal sequence
5. **Analysis**: Compare results to standards

---

## Detailed Flow

### Step 1: User Request Analysis

**Input**: 
```
"Analyze my tennis serve - check ball toss height, 
racket angle at contact, and body rotation"
```

**Processing**:
- Parse request
- Extract: sport (tennis), activity (serve), metrics (toss height, racket angle, rotation)
- Identify: technique type, analysis requirements

**Output**:
```python
{
    "sport": "tennis",
    "activity": "serve",
    "requested_metrics": [
        "ball_toss_height",
        "racket_angle_at_contact",
        "body_rotation"
    ],
    "analysis_type": "technique_analysis"
}
```

---

### Step 2: Deep Search & Research

**Purpose**: Research what constitutes good technique

**Sources**:
- Web search (Tavily, SerpAPI, Perplexity)
- Academic databases (if accessible)
- Sport-specific knowledge bases
- Existing standards (FIG, PGA, ITF, etc.)

**Query Generation**:
```
Queries:
- "tennis serve proper technique ball toss height"
- "tennis serve racket angle at contact biomechanics"
- "tennis serve body rotation professional standards"
- "tennis serve common errors and corrections"
```

**Research Aggregation**:
```python
{
    "technique": "tennis_serve",
    "standards": {
        "ball_toss_height": {
            "optimal": "2-3 feet above head",
            "minimum": "1.5 feet",
            "common_error": "toss too low"
        },
        "racket_angle_at_contact": {
            "optimal": "45° for flat serve",
            "range": "40-50°",
            "common_error": "too vertical or too horizontal"
        },
        "body_rotation": {
            "optimal": "rotate through contact",
            "measurement": "shoulder rotation angle",
            "common_error": "insufficient rotation"
        }
    },
    "key_phases": ["toss", "windup", "contact", "follow-through"],
    "critical_metrics": [
        "ball_toss_height",
        "racket_angle_at_contact",
        "body_rotation_angle",
        "temporal_sequence"
    ]
}
```

---

### Step 3: Reasoning: Data Requirements

**Purpose**: Determine what CV data is needed

**Analysis**:
```
Research says we need:
- Ball toss height → Need: ball position over time
- Racket angle → Need: racket position/orientation
- Body rotation → Need: body pose keypoints
- Temporal sequence → Need: action phases

CV Data Requirements:
1. Ball tracking (object detection + tracking)
2. Racket detection (object detection + orientation)
3. Body pose (pose estimation)
4. Temporal analysis (action recognition)
```

**Output**:
```python
{
    "required_data": [
        {
            "type": "object_tracking",
            "object": "ball",
            "metrics": ["position", "height", "trajectory"]
        },
        {
            "type": "object_detection",
            "object": "racket",
            "metrics": ["position", "angle", "orientation"]
        },
        {
            "type": "pose_estimation",
            "body_parts": ["shoulders", "hips", "torso"],
            "metrics": ["rotation_angle", "alignment"]
        },
        {
            "type": "action_recognition",
            "action": "tennis_serve",
            "phases": ["toss", "windup", "contact", "follow-through"]
        }
    ]
}
```

---

### Step 4: Tool Planning

**Purpose**: Map data requirements → CV tools

**Tool Selection**:
```
Required: Ball tracking
→ Tool: ObjectDetectionTool + TrackingTool
→ Model: YOLO (object detection) + DeepSORT (tracking)

Required: Racket detection + angle
→ Tool: ObjectDetectionTool + OrientationEstimator
→ Model: YOLO (detection) + Custom (orientation)

Required: Body pose
→ Tool: PoseEstimationTool
→ Model: HRNet (high precision for angles)

Required: Action recognition
→ Tool: ActionRecognitionTool
→ Model: ActionNet or SlowFast
```

**Execution Plan**:
```python
{
    "sequence": [
        {
            "step": 1,
            "tool": "ObjectDetectionTool",
            "model": "yolo_object",
            "purpose": "Detect ball and racket",
            "output": "detections"
        },
        {
            "step": 2,
            "tool": "TrackingTool",
            "model": "deepsort",
            "purpose": "Track ball trajectory",
            "depends_on": [1],
            "output": "ball_trajectory"
        },
        {
            "step": 3,
            "tool": "PoseEstimationTool",
            "model": "hrnet",
            "purpose": "Estimate body pose",
            "output": "keypoints"
        },
        {
            "step": 4,
            "tool": "ActionRecognitionTool",
            "model": "action_net",
            "purpose": "Recognize serve phases",
            "depends_on": [3],
            "output": "action_phases"
        },
        {
            "step": 5,
            "tool": "MetricCalculator",
            "purpose": "Calculate requested metrics",
            "depends_on": [2, 3, 4],
            "output": "metrics"
        },
        {
            "step": 6,
            "tool": "StandardsComparator",
            "purpose": "Compare to tennis serve standards",
            "depends_on": [5],
            "output": "analysis"
        }
    ]
}
```

---

### Step 5: Execution

**Workflow**:
1. Load required models (lazy loading)
2. Execute tools in sequence
3. Handle dependencies
4. Aggregate outputs
5. Calculate metrics
6. Compare to standards

**Error Handling**:
- If tool fails → try fallback model
- If model unavailable → use alternative
- If partial data → still provide analysis

---

### Step 6: Analysis & Reporting

**Output**:
```python
{
    "technique": "tennis_serve",
    "metrics": {
        "ball_toss_height": {
            "value": 1.8,  # feet
            "standard": "2-3 feet",
            "status": "below_optimal",
            "gap": 0.2
        },
        "racket_angle_at_contact": {
            "value": 48,  # degrees
            "standard": "45°",
            "status": "within_range",
            "gap": 3
        },
        "body_rotation": {
            "value": 35,  # degrees
            "standard": "45°+",
            "status": "insufficient",
            "gap": 10
        }
    },
    "insights": [
        "Ball toss is slightly low - aim for 2-3 feet above head",
        "Racket angle is good at contact",
        "Body rotation is insufficient - focus on rotating through contact"
    ],
    "recommendations": [
        "Practice higher ball toss",
        "Focus on body rotation during serve",
        "Maintain current racket angle"
    ]
}
```

---

## Integration with Current cvMLAgent

### Extend `model_selector.py`

**Current**: Selects models based on user requests

**Enhanced**: 
- Add deep search before selection
- Use research findings to inform selection
- Plan tool sequence based on research

### Extend `ml_workflow.py`

**Current**: Executes workflow steps

**Enhanced**:
- Add deep search step
- Add reasoning step
- Enhanced planning from research
- Multi-tool orchestration

### Extend `memory_integration.py`

**Current**: FIG standards (gymnastics)

**Enhanced**:
- Multi-sport standards
- Sport detection
- Standards routing

### New Module: `deep_search_reasoning.py`

**Purpose**: Research and reason about techniques

**Functions**:
- `research_technique(sport, activity)` → research findings
- `reason_about_data_needs(research)` → data requirements
- `plan_tool_execution(requirements)` → execution plan

---

## Benefits

1. **Research-Informed**: Analysis based on actual research
2. **Intelligent Selection**: Tools selected based on research needs
3. **Comprehensive**: Handles any sport/activity
4. **Extensible**: Easy to add new capabilities
5. **Robust**: Multiple fallbacks, error handling

---

## Example: Yoga Pose Analysis

**User**: "Analyze my downward dog pose - check alignment and flexibility"

**Deep Search**:
- Research yoga pose standards
- Find alignment principles
- Identify flexibility requirements

**Reasoning**:
- Need: body alignment (pose estimation)
- Need: joint angles (pose estimation)
- Need: flexibility metrics (pose + analysis)

**Tool Plan**:
1. PoseEstimationTool (HRNet for precision)
2. AlignmentAnalyzer (calculate alignment)
3. FlexibilityCalculator (joint angles)
4. StandardsComparator (yoga pose standards)

**Output**:
- Alignment analysis
- Flexibility assessment
- Recommendations for improvement

---

This architecture maintains your current structure while adding comprehensive reasoning and multi-sport capabilities.






