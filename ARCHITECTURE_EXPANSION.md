# Architecture Expansion: From Gymnastics to Universal CV Agent

## Current State (cvMLAgent)

**Focus**: Gymnastics analytics with HRNet pose estimation

**Components**:
- Model selector (HRNet vs YOLO)
- CV tools (pose, person, face, weight)
- Technique metrics (gymnastics-specific)
- FIG standards integration
- Agentic ML workflow

---

## Target State: Universal CV Workflow Agent

**Focus**: All sports, activities, posture, exercises with comprehensive CV capabilities

---

## Key Architectural Additions Needed

### 1. **Deep Search & Reasoning Layer**

**Location**: New module `deep_search_reasoning/`

**Purpose**: 
- Research what constitutes "good technique" for any sport/activity
- Aggregate knowledge from multiple sources
- Generate analysis plans based on research

**Flow**:
```
User: "Analyze my golf swing"
    ↓
Deep Search: Research golf swing biomechanics, PGA standards, common errors
    ↓
Reasoning: Determine needed metrics (club path, body rotation, timing)
    ↓
Plan: Map metrics → CV tools (pose, object detection, temporal analysis)
```

**Integration Points**:
- Extends current `model_selector.py` reasoning
- Feeds into `ml_workflow.py` planning
- Uses `memory_integration.py` for standards

---

### 2. **CV Model Repository**

**Location**: New module `model_repository/`

**Purpose**: Unified registry of all CV models

**Structure**:
```
model_repository/
├── registry.py           # Central model registry
├── loader.py            # Dynamic model loading
├── adapter.py           # Format conversion
└── catalog.json         # Model catalog (capabilities, sports, etc.)
```

**Key Features**:
- **Standardized Interface**: All models use same interface
- **Capability Mapping**: Map capabilities → models
- **Sport Tagging**: Models tagged by supported sports
- **Format Conversion**: Convert between model formats
- **Lazy Loading**: Load models on demand

**Example Registry Entry**:
```json
{
  "id": "hrnet_pose_coco",
  "type": "pose_estimation",
  "capabilities": ["pose_keypoints", "joint_angles"],
  "sports": ["gymnastics", "dance", "yoga", "general"],
  "format": "onnx",
  "interface": "standard_pose_estimator"
}
```

---

### 3. **Extended CV Tools**

**Current Tools** → **Expanded Tools**

**Detection**:
- ✅ PersonDetectionTool (existing)
- ✅ FaceDetectionTool (existing)
- ➕ ObjectDetectionTool (new: balls, equipment, etc.)
- ➕ EquipmentDetectionTool (new: sport-specific equipment)
- ➕ ActionDetectionTool (new: detect actions/activities)

**Segmentation**:
- ➕ InstanceSegmentationTool (SAM, Mask R-CNN)
- ➕ SemanticSegmentationTool (body parts, equipment)
- ➕ PanopticSegmentationTool (combined instance + semantic)

**Action Recognition**:
- ➕ TemporalActionTool (recognize actions over time)
- ➕ ActivityClassificationTool (classify activities)
- ➕ PhaseDetectionTool (detect action phases)

**Pose & Body** (Enhanced):
- ✅ PoseEstimationTool (existing, keep)
- ➕ HandPoseTool (hand landmarks)
- ➕ FaceLandmarksTool (detailed face)
- ➕ BodyShape3DTool (3D body shape)

**Tracking**:
- ➕ BallTrackingTool (ball trajectory)
- ➕ EquipmentTrackingTool (equipment movement)
- ➕ MultiPersonTrackingTool (multiple people)

---

### 4. **Multi-Sport Standards System**

**Current**: FIG standards (gymnastics only)

**Expanded**: Multi-sport standards

**Structure**:
```
standards/
├── gymnastics/
│   └── fig_standards.json (existing)
├── golf/
│   ├── pga_standards.json
│   └── biomechanics.json
├── tennis/
│   ├── itf_standards.json
│   └── serve_analysis.json
├── yoga/
│   └── pose_alignment.json
└── general/
    ├── posture_standards.json
    └── exercise_form.json
```

**Integration**:
- Extend `memory_integration.py` to support multiple sports
- Add sport detection/classification
- Route to appropriate standards

---

### 5. **Enhanced Reasoning Planner**

**Current**: `model_selector.py` selects models based on user requests

**Enhanced**: Deep search → reasoning → tool planning

**New Flow**:
```
1. User Request
   "Analyze my tennis serve"

2. Deep Search
   - Research tennis serve standards
   - Find biomechanical principles
   - Identify key metrics

3. Reasoning
   - What data needed? (ball position, racket angle, body rotation)
   - What tools provide that? (object detection, pose, tracking)
   - What sequence? (detect → track → analyze)

4. Tool Planning
   - Select tools from repository
   - Plan execution sequence
   - Handle dependencies

5. Execution
   - Run tools
   - Aggregate outputs
   - Calculate metrics

6. Analysis
   - Compare to standards
   - Generate insights
   - Provide recommendations
```

---

### 6. **Action Description System**

**Purpose**: Describe actions in natural language

**Components**:
- Action recognition (what action is happening?)
- Temporal analysis (how does it progress?)
- Description generation (natural language description)

**Example**:
```
Input: Video of golf swing
Output: 
"The golfer performs a full swing with proper form. 
The backswing shows good rotation (45°), but the 
downswing has early release. The follow-through 
is complete with good balance."
```

---

## How to Adapt Current cvMLAgent

### Step 1: Keep Core Architecture ✅
- **Keep**: Model selector, workflow, memory integration
- **Keep**: Current CV tools (pose, person, face)
- **Keep**: Technique metrics system

### Step 2: Add Model Repository
- Create `model_repository/` module
- Register all models (HRNet, YOLO, future models)
- Standardize interfaces
- Enable dynamic loading

### Step 3: Add Deep Search
- Create `deep_search_reasoning/` module
- Integrate web search APIs
- Research technique standards
- Generate analysis plans

### Step 4: Extend CV Tools
- Add new tool classes (segmentation, action recognition)
- Register in model repository
- Integrate into workflow

### Step 5: Multi-Sport Standards
- Extend `memory_integration.py`
- Add sport detection
- Support multiple standards formats

### Step 6: Enhanced Reasoning
- Improve `model_selector.py` with deep search input
- Enhance `ml_workflow.py` planning
- Add action description

---

## Example: Golf Swing Analysis

**Current cvMLAgent**: Would use HRNet for pose, calculate basic metrics

**Enhanced Agent**:

1. **Deep Search**:
   ```
   Research: "golf swing biomechanics proper form"
   Findings:
   - Club path should be inside-out
   - Body rotation 45° in backswing
   - Weight transfer critical
   - Common error: early release
   ```

2. **Reasoning**:
   ```
   Required data:
   - Club position/angle (object detection)
   - Body rotation (pose estimation)
   - Weight distribution (pose + analysis)
   - Temporal sequence (action recognition)
   ```

3. **Tool Selection**:
   ```
   - ObjectDetectionTool (detect club)
   - PoseEstimationTool (body keypoints)
   - ActionRecognitionTool (swing phases)
   - TemporalAnalyzer (sequence analysis)
   ```

4. **Execution**:
   ```
   - Detect club in each frame
   - Estimate body pose
   - Recognize swing phases
   - Calculate metrics
   - Compare to golf standards
   ```

5. **Output**:
   ```
   "Your golf swing shows good body rotation (42°), 
   but the club path is outside-in (should be inside-out). 
   The downswing has early release, causing loss of power."
   ```

---

## Key Design Decisions

### 1. **Model Repository vs. Direct Imports**
- **Repository**: Centralized, easier to manage, dynamic
- **Direct**: Simpler, but harder to extend
- **Recommendation**: Use repository pattern

### 2. **Deep Search Integration**
- **When**: Before tool selection (research informs selection)
- **How**: Web search APIs, cached results, LLM summarization
- **Output**: Research findings → reasoning → tool plan

### 3. **Standards Format**
- **Unified Format**: All sports use same JSON structure
- **Sport-Specific**: Each sport has its own standards file
- **Extensible**: Easy to add new sports

### 4. **Tool Chaining**
- **Sequential**: Tools run in order (when dependencies exist)
- **Parallel**: Independent tools run simultaneously
- **Conditional**: Some tools only if others succeed

---

## Benefits of This Architecture

1. **Universal**: Works for any sport/activity
2. **Research-Informed**: Deep search guides analysis
3. **Extensible**: Easy to add models, sports, capabilities
4. **Intelligent**: Reasoning selects optimal tools
5. **Comprehensive**: Detection, segmentation, action, analysis

---

## Migration Strategy

**Phase 1** (Keep + Extend):
- Keep current architecture
- Add model repository
- Add deep search layer
- Extend standards system

**Phase 2** (Add Capabilities):
- Add segmentation tools
- Add action recognition
- Add object detection

**Phase 3** (Enhance Reasoning):
- Improve planning from research
- Add action description
- Multi-sport support

This approach maintains your current working system while gradually adding comprehensive capabilities.






