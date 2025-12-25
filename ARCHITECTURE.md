# CV ML Agent Architecture

## Overview

The CV ML Agent is an agentic ML workflow system designed for gymnastics analytics. It intelligently selects and orchestrates multiple computer vision models based on user requests and technique requirements.

## Key Components

### 1. Model Selector (`model_selector.py`)
**Purpose**: Intelligently selects ML models with reasoning

**Features**:
- Analyzes user requests to determine required capabilities
- Maps capabilities to model types (pose, face, person, weight)
- Selects specific model variants (YOLO, HRNet, MediaPipe) based on:
  - Requested metrics (e.g., HRNet for detailed stiffness analysis)
  - Available resources
  - Performance requirements
- Provides reasoning for each selection decision
- Determines optimal workflow sequence with dependency management

**Example Reasoning**:
```
User requests: "track height off floor, impact force, landing bend angles"
→ Required capabilities: height_off_floor, impact_force, landing_bend_angles
→ Model type needed: pose_estimation
→ Variant selected: HRNet (for detailed joint angles needed for stiffness)
→ Workflow: Person detection → Pose estimation → Metric extraction → Standards comparison
```

### 2. CV Tools (`cv_tools.py`)
**Purpose**: Provides multiple computer vision tools

**Tools**:
- **FaceDetectionTool**: MediaPipe and OpenCV DNN face detection
- **WeightDetectionTool**: Body weight/shape estimation from pose keypoints
- **PoseEstimationTool**: Multiple models (YOLO, HRNet, MediaPipe)
- **PersonDetectionTool**: YOLO and MediaPipe person detection

**Design**:
- Each tool supports multiple model variants
- Graceful fallback if preferred model unavailable
- Consistent interface across tools

### 3. Technique Metrics (`technique_metrics.py`)
**Purpose**: Calculates technique-specific metrics based on user requests

**Metrics Supported**:
- **Height off floor**: Hip/center of mass height above ground
- **Impact force**: Estimated from landing velocity (F = m * a)
- **Landing bend angles**: Knee, hip, ankle angles during landing
- **Stiffness**: Joint rigidity from angle consistency
- **Knee straightness**: Extension angle measurement
- **Basic metrics**: Body alignment, split angles, etc.

**Design**:
- Metrics calculated on-demand based on user requests
- Uses pose keypoints from CV tools
- Supports temporal metrics (velocity, acceleration) with previous frame data

### 4. Memory Integration (`memory_integration.py`)
**Purpose**: Connects to existing FIG standards memory indexes

**Features**:
- Imports memory retrieval from videoAgent
- Accesses `COMPREHENSIVE_TECHNIQUE_METRIC_MAPPING`
- Compares metrics to FIG standards
- Provides compliance analysis

**Integration**:
- Uses same memory system as videoAgent
- Compatible with existing technique mappings
- Fallback if memory retrieval unavailable

### 5. ML Workflow (`ml_workflow.py`)
**Purpose**: Orchestrates the agentic ML workflow

**Workflow Steps**:
1. **Initialize**: Analyze technique and user requests
2. **Select Models**: Use model selector to choose models
3. **Plan Sequence**: Determine processing order with dependencies
4. **Execute Steps**: Run each step in sequence
5. **Chain Outputs**: Use outputs from previous steps
6. **Compare Standards**: Compare final metrics to FIG standards
7. **Provide Analysis**: Comprehensive feedback

**State Management**:
- Tracks workflow state across steps
- Stores intermediate results
- Manages dependencies between steps
- Provides progress updates

### 6. Main Agent (`main.py`)
**Purpose**: Main entry point and agent setup

**Features**:
- Initializes all components
- Sets up vision-agents framework
- Configures LLM (Gemini or OpenAI)
- Handles video stream processing
- Provides user interface

## Workflow Example

### User Request:
"Analyze my back handspring - track height off floor, impact force, and knee straightness"

### Agent Processing:

1. **Model Selection**:
   ```
   User requests → Required capabilities → Model types → Model variants
   ["height", "impact", "knee"] → ["height_off_floor", "impact_force", "knee_straightness"]
   → ["pose_estimation"] → ["HRNet"] (for detailed analysis)
   ```

2. **Workflow Sequence**:
   ```
   Step 1: Person Detection (YOLO)
   Step 2: Pose Estimation (HRNet) [depends on Step 1]
   Step 3: Metric Extraction [depends on Step 2]
     - Calculate height_off_floor
     - Calculate impact_force (needs previous frame)
     - Calculate knee_straightness
   Step 4: FIG Standards Comparison [depends on Step 3]
   ```

3. **Execution**:
   - Detects person in frame
   - Extracts detailed pose keypoints using HRNet
   - Calculates requested metrics
   - Compares to FIG standards for back handspring
   - Provides comprehensive analysis

4. **Output**:
   ```
   Metrics:
   - height_off_floor_meters: 0.85
   - impact_force_N: 2450
   - knee_straightness_avg: 0.92
   
   FIG Standards:
   - Height: ✅ Meets standard (min: 0.8m)
   - Impact force: ⚠️  High (recommend: <2000N)
   - Knee straightness: ✅ Excellent (>0.9)
   
   Recommendations:
   - Reduce landing impact by improving landing technique
   - Maintain current height and knee extension
   ```

## Integration Points

### With videoAgent:
- **Memory**: Shares FIG standards memory indexes
- **Metrics**: Compatible metric formats
- **Techniques**: Uses same technique mappings

### With External Models:
- **YOLO**: Auto-downloads models via ultralytics
- **HRNet**: Requires model files (optional)
- **MediaPipe**: Included in package

### With Vision-Agents Framework:
- **Stream Processing**: Uses getstream for video
- **LLM**: Uses Gemini or OpenAI for reasoning
- **Processors**: Integrates YOLO pose processor

## Extensibility

### Adding New Metrics:
1. Add calculation method in `technique_metrics.py`
2. Add keyword detection in `calculate_metrics()`
3. Add capability mapping in `model_selector.py`

### Adding New Models:
1. Add variant to `ModelVariant` enum
2. Add initialization in corresponding tool
3. Add capability mapping

### Adding New Tools:
1. Create tool class in `cv_tools.py`
2. Add to `cv_tools` dictionary in `main.py`
3. Add workflow step in `ml_workflow.py`

## Performance Considerations

- **Model Selection**: Chooses fastest model that meets requirements
- **Parallel Processing**: Face detection can run in parallel with pose
- **Caching**: Intermediate results stored for reuse
- **Resource Management**: Selects models based on available resources

## Error Handling

- **Graceful Degradation**: Falls back to available models if preferred unavailable
- **Missing Data**: Handles missing keypoints gracefully
- **Model Failures**: Continues with alternative models
- **Memory Integration**: Falls back if memory retrieval unavailable







